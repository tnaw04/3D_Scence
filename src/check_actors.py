"""Run from project root in background Blender."""

from pathlib import Path
import sys
from math import radians
import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import actors

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
all_jaws = []
for name, x, h in [("Sukuna", -0.45, 1.85), ("Jogo", 0.45, 1.48)]:
    root, joints = actors.build(name)
    root.location.x = x
    bpy.context.view_layer.update()
    assert {"hips", "chest", "head", "jaw"} <= joints.keys()
    for side in (".L", ".R"):
        for (
            joint
        ) in "upper lower hand thigh shin foot thumb index middle ring pinky".split():
            assert joint + side in joints
    objects = root.children_recursive
    assert any(o.type == "ARMATURE" and len(o.pose.bones) >= 26 for o in objects)
    meshes = [o for o in objects if o.type == "MESH"]
    heights = [(o.matrix_world @ v.co).z for o in meshes for v in o.data.vertices]
    tris = sum(len(f.vertices) - 2 for o in meshes for f in o.data.polygons)
    print(name, len(objects), tris, min(heights), max(heights))
    assert abs(min(heights)) < 0.001 and abs(max(heights) - h) < 0.012
    assert len(objects) < 280 and 20000 <= tris <= 55000
    finger = next(o for o in joints["index.L"].children if o.type == "MESH")
    point = lambda: finger.matrix_world @ finger.data.vertices[0].co
    neutral = point()
    joints["lower.L"].rotation_euler.x = -1
    bpy.context.view_layer.update()
    rig = next(o for o in objects if o.type == "ARMATURE")
    for key, ctrl in joints.items():
        assert (
            rig.matrix_world @ rig.pose.bones[key].head - ctrl.matrix_world.translation
        ).length < 1e-5, key
    assert point().y < neutral.y - 0.2
    joints["lower.L"].rotation_euler.x = 0

    bpy.context.view_layer.update()
    for suffix, direction in [(".L", 1), (".R", -1)]:
        for digit in ("thumb", "index", "middle", "ring", "pinky"):
            ctrl = joints[digit + suffix]
            mesh = next(
                o
                for o in ctrl.children
                if o.type == "MESH"
                and o.data.materials[0].name.startswith(("Skin.", "Ash."))
            )
            tip = min(mesh.data.vertices, key=lambda v: v.co.z).co
            rest = mesh.matrix_world @ tip
            ctrl.rotation_euler.y = direction * 0.75
            bpy.context.view_layer.update()
            assert direction * (rest.x - (mesh.matrix_world @ tip).x) > 0.025, ctrl.name
            ctrl.rotation_euler.y = 0
    jaw = joints["jaw"]
    all_jaws.append(jaw)
    lip = next(
        o
        for o in jaw.children
        if o.type == "MESH" and o.data.materials[0].name.startswith(("Skin.", "Ash."))
    )
    edge = min(lip.data.vertices, key=lambda v: v.co.y).co
    rest = lip.matrix_world @ edge
    jaw.rotation_euler.x = radians(7)
    bpy.context.view_layer.update()
    opening = rest.z - (lip.matrix_world @ edge).z
    print(name, "jaw movement", round(opening * 1000, 2), "mm")
    assert 0.006 < opening < 0.018
    jaw.rotation_euler.x = 0

scene.render.engine = "CYCLES"
scene.cycles.samples = 8
scene.cycles.use_denoising = False
scene.cycles.max_bounces = 1
scene.world = bpy.data.worlds.new("Studio")
scene.world.color = (0.53, 0.55, 0.61)
scene.view_settings.view_transform = "Standard"
bpy.ops.object.light_add(type="AREA", location=(-2, -3, 4))
light = bpy.context.object
light.rotation_euler = (
    (Vector((0, 0, 1)) - light.location).to_track_quat("-Z", "Y").to_euler()
)
light.data.energy = 250
light.data.size = 3
bpy.ops.object.camera_add()
cam = scene.camera = bpy.context.object
cam.data.type = "ORTHO"
scene.render.resolution_x = scene.render.resolution_y = 800
for label, x, z, offset, width in [
    ("front", 0, 0.93, (0, -4, 0), 2),
    ("Sukuna", -0.45, 1.64, (2, -4, 0), 0.51),
    ("Jogo", 0.45, 1.24, (-2, -4, 1), 0.63),
    ("Sukuna-open", -0.45, 1.595, (1, -4, 0), 0.23),
    ("Jogo-open", 0.45, 1.17, (-1, -4, 0), 0.32),
]:
    for jaw in all_jaws:
        jaw.rotation_euler.x = radians(7) if label.endswith("-open") else 0
    cam.location = Vector((x, 0, z)) + Vector(offset)
    cam.rotation_euler = (-Vector(offset)).to_track_quat("-Z", "Y").to_euler()
    cam.data.ortho_scale = width
    scene.render.filepath = str(
        Path(__file__).resolve().parents[1] / "work" / ("actors-" + label + ".png")
    )
    bpy.ops.render.render(write_still=True)
