"""Geometry and delivery checks, run in background Blender from the repository root."""

import sys
from pathlib import Path
import bpy
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

sys.path.insert(0, str(Path(__file__).resolve().parent))
import clay

level = int(sys.argv[sys.argv.index("--") + 1])
scene = bpy.context.scene if "--saved" in sys.argv else clay.build(level)
base = bpy.data.scenes["02 | Proportions"]
body = base.objects["Foundation"]
print("Dimensions", body.dimensions, flush=True)
assert 0.75 < body.dimensions.x < 0.80 and 1.54 < body.dimensions.z < 1.56
for side, sign in [("L", 1), ("R", -1)]:
    foot = base.objects["Foot." + side]
    assert min(abs(v.co.z) for v in foot.data.vertices) < 0.001
    assert min(v.co.z for v in foot.data.vertices) > -0.001
    hand = base.objects["Hand." + side]
    assert min(sign * v.co.x for v in hand.data.vertices) > 0.26
    assert 0.72 < min(v.co.z for v in hand.data.vertices) < 0.83
assert len(clay.ANGLES) == 4
for sc in bpy.data.scenes:
    meshes = [ob for ob in sc.objects if ob.type == "MESH"]
    points = [ob.matrix_world @ Vector(v) for ob in meshes for v in ob.bound_box]
    assert 1.77 < max(v.z for v in points) < 1.89
    for obj in meshes:
        assert obj.data.polygons and not obj.data.color_attributes
        assert len(obj.data.materials) == 1, obj.name
        diffuse = obj.data.materials[0].diffuse_color[:3]
        assert max(diffuse) - min(diffuse) < 0.00001
    if level < 4:
        for angle in clay.ANGLES:
            clay.frame(sc, angle)
            for p in points:
                pt = world_to_camera_view(sc, sc.camera, p)
                assert 0.01 < pt.x < 0.99 and 0.01 < pt.y < 0.99, (angle, pt)
    print(sc.name, len(meshes), "meshes", round(max(v.z for v in points), 3), "m")
if level >= 2:
    for name in (
        "Skull",
        "Brows",
        "Eyes",
        "Lids",
        "Mouth",
        "Ears",
        "Cropped hair",
        "Crest",
        "Emblems",
    ):
        assert name in base.objects, name
    import bmesh

    for relief in ("Emblems", "Mouth", "Brows", "Lids"):
        bm = bmesh.new()
        bm.from_mesh(base.objects[relief].data)
        assert bm.calc_volume(signed=True) > 0, relief
        bm.free()
    head = base.objects["Skull"]
    assert min(v.co.y for v in head.data.vertices) < -0.12
    assert base.objects["Lids"].dimensions.y > 0.018
    assert base.objects["Ears"].dimensions.x > 0.19
    crest = base.objects["Crest"]
    assert crest.dimensions.x > 0.26 and max(v.co.z for v in crest.data.vertices) > 1.81
    # Every root centre must be in the volume of the skull or the hair cap.
    from mathutils.bvhtree import BVHTree

    volumes = [
        BVHTree.FromObject(base.objects[name], bpy.context.evaluated_depsgraph_get())
        for name in ("Cropped hair", "Skull")
    ]
    roots = crest["Root positions"]
    assert len(roots) > 20
    for root in roots:
        p = Vector(root)

        def inside(tree):
            co, normal, _, _ = tree.find_nearest(p)
            return (p - co).dot(normal) <= 0.0001

        assert any(inside(t) for t in volumes), p
    print(len(roots), "locks rooted")
if level >= 3:
    assert len(bpy.data.scenes) == 2 and scene.name == "01 | Uniform"
    assert "Foundation" not in scene.objects and "Jacket" not in base.objects
    for name in ("Hand.L", "Hand.R", "Skull", "Brows", "Emblems", "Crest"):
        assert base.objects[name] == scene.objects[name]
    for name in (
        "Jacket",
        "Cowl",
        "Hood",
        "Trousers",
        "Sleeve.L",
        "Sleeve.R",
        "Boot.L",
        "Boot.R",
        "Throat",
    ):
        assert scene.objects[name].type == "MESH"
    for side in ("L", "R"):
        points = scene.objects["Boot." + side].data.vertices
        assert abs(min(v.co.z for v in points)) < 0.0001
    assert scene.objects["Cowl"].dimensions.x > 0.3
    bm = bmesh.new()
    bm.from_mesh(scene.objects["Cowl"].data)
    assert not any(e.is_boundary for e in bm.edges), "Collar needs a lining"
    bm.free()
    assert scene.objects["Jacket"].dimensions.x > 0.41
    print("PASS separate suit, shared head and hands")
if level >= 4:
    assert scene.frame_start == 1 and scene.frame_end == 192 and scene.render.fps == 24
    assert not bpy.utils.blend_paths(absolute=True)
    assert not bpy.data.libraries and not bpy.data.armatures
    assert len(bpy.data.materials) == 1
    assert base.camera == scene.camera
    assert all(
        not ob.animation_data and not ob.modifiers
        for ob in bpy.data.objects
        if ob.type == "MESH"
    )
    for sc in (base, scene):
        bpy.context.window.scene = sc
        assert sc.frame_end == 192 and sc.render.fps == 24
        assert all(
            x in sc.collection.children
            for x in ("02 | Hair", "03 | Relief", "04 | Hands")
        )
        for cam in (sc.camera, sc.objects["Portrait"]):
            pos = []
            for f in (1, 49, 97, 145, 193):
                sc.frame_set(f)
                evaluated = cam.evaluated_get(bpy.context.evaluated_depsgraph_get())
                m = evaluated.matrix_world.copy()
                pos.append(m)
                if cam == sc.camera:
                    for obj in sc.objects:
                        if obj.type != "MESH":
                            continue
                        for bound in obj.bound_box:
                            p = world_to_camera_view(
                                sc, evaluated, obj.matrix_world @ Vector(bound)
                            )
                            assert 0.01 < p.x < 0.99 and 0.01 < p.y < 0.99, (
                                obj.name,
                                f,
                                p,
                            )
            assert (
                max(
                    abs(x - y)
                    for row1, row2 in zip(pos[0], pos[-1])
                    for x, y in zip(row1, row2)
                )
                < 0.00001
            )
            assert all(
                (a.translation - b.translation).length > 4 for a, b in zip(pos, pos[1:])
            )
        sc.frame_set(1)
    print(
        "PASS static meshes, two synchronized camera views, closed loop, independent file"
    )
print("PASS clay", level)
