"""Run in a new background Blender, e.g. -P src/test_studio.py -- 1."""

from pathlib import Path
import sys
import bpy
from mathutils import Vector

src = Path(__file__).resolve().parent
sys.path.insert(0, str(src))
level = int(sys.argv[sys.argv.index("--") + 1])
import studio

scene = studio.build(level)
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
