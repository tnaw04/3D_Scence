"""Run in a new background Blender, e.g. -P src/test_studio.py -- 1."""

from pathlib import Path
import sys
import bpy
from mathutils import Vector

src = Path(__file__).resolve().parent
sys.path.insert(0, str(src))
level = int(sys.argv[sys.argv.index("--") + 1])
import studio

scene = bpy.context.scene if "--saved" in sys.argv else studio.build(level)
meshes = [o for o in scene.objects if o.type == "MESH"]
assert not any(o.name.startswith("Jogo") for o in scene.objects)
assert all(o.data.polygons for o in meshes)
limits = [(m.matrix_world @ Vector(p)).z for m in meshes for p in m.bound_box]
if level != 2:
    assert min(limits) > -0.012 and min(limits) < 0.012 and 1.79 < max(limits) < 1.91, (
        min(limits),
        max(limits),
    )
assert len(studio.ANGLES) == 3 and scene.camera.data.type == "ORTHO"
print(
    "PASS studio",
    level,
    len(meshes),
    "meshes",
    round(min(limits), 3),
    round(max(limits), 3),
)
if level >= 2:
    for name in ("Face", "Marks", "Hair", "Eyes", "Lips"):
        assert name in scene.objects, name
    assert len(scene.objects["Face"].data.vertices) > 3000
    assert max(p.co.z for p in scene.objects["Hair"].data.vertices) > 1.81
    assert all(m.data.color_attributes.active_color for m in meshes)
if level >= 3:
    for name in (
        "Tunic",
        "Cowl",
        "Hood",
        "Sleeve.L",
        "Forearm.R",
        "Leg.R",
        "High top.L",
        "Palm.L",
        "Index.R",
    ):
        ob = scene.objects.get(name)
        assert ob and len(ob.data.vertices) > 100 and ob.data.materials, name
    assert scene.objects["Cowl"].dimensions.x > 0.285
    assert max(limits) - min(limits) > 1.82
    assert all(len(m.data.materials) > 0 for m in meshes)
if level >= 4:
    rig = scene.objects.get("Sukuna | Rig")
    assert rig is not None and len(rig.data.bones) >= 50
    for mesh in meshes:
        assert any(m.type == "ARMATURE" and m.object == rig for m in mesh.modifiers), (
            mesh.name
        )
        assert all(
            abs(sum(g.weight for g in v.groups) - 1) < 0.0001
            for v in mesh.data.vertices
        ), mesh.name
    from mathutils import Quaternion

    def sample(name, index):
        bpy.context.view_layer.update()
        ob = scene.objects[name].evaluated_get(bpy.context.evaluated_depsgraph_get())
        return ob.matrix_world @ ob.data.vertices[index].co

    def bend(name, key, z):
        mesh = scene.objects[name]
        mixed = [
            v.index
            for v in mesh.data.vertices
            if len(v.groups) >= 2 and abs(v.co.z - z) < 0.028
        ]
        assert len(mixed) > 8, (name, key)
        end = min(mesh.data.vertices, key=lambda v: v.co.z).index
        start = sample(name, end)
        joint = sample(name, mixed[0])
        bone = rig.pose.bones[key]
        old = bone.matrix_basis.copy()
        bone.rotation_mode = "QUATERNION"
        bone.rotation_quaternion = Quaternion((1, 0, 0), 0.81)
        assert (sample(name, end) - start).length > 0.025, key
        assert (sample(name, mixed[0]) - joint).length > 0.0005, key
        bone.matrix_basis = old
        print("PASS bend", key, len(mixed), "blended vertices near joint")

    for side in (".L", ".R"):
        bend("Forearm" + side, "Forearm" + side, 1.171)
        bend("Leg" + side, "Calf" + side, 0.510)
        bend("Middle" + side, "Middle.01" + side, 0.843)
if level == 5:
    assert scene.frame_start == 1 and scene.frame_end == 192 and scene.render.fps == 24
    assert not bpy.utils.blend_paths(absolute=True)
    assert len([o for o in scene.objects if o.type == "CAMERA"]) == 2
    for obj in [o for o in scene.objects if o.type == "CAMERA"]:
        seen = []
        for f in [1, 49, 97, 145, 193]:
            scene.frame_set(f)
            seen.append(obj.matrix_world.translation.copy())
        assert (seen[0] - seen[4]).length < 0.00005
        assert all((seen[i + 1] - seen[i]).length > 4 for i in range(4))
    print("PASS full orbit, two cameras, no dependencies")
