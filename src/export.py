"""Read evaluated Blender geometry, object transforms, and camera animation."""

import sys, bpy, os, time
import numpy as np
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BASE / "src"))
from shotlist import SHOTS

scene = bpy.context.scene
cam = scene.camera
joint = []
data = {}
pose = {}
vids = []
types = {"glow": 1, "sign": 2, "lava": 3, "fire": 4, "spark": 5, "smoke": 6}


def extract(o):
    mesh = o.data
    mesh.calc_loop_triangles()
    tris = mesh.loop_triangles
    count = len(tris)
    v = np.empty(len(mesh.vertices) * 3, dtype="f")
    mesh.vertices.foreach_get("co", v)
    idx = np.empty(count * 3, dtype=np.int32)
    tris.foreach_get("vertices", idx)
    xyz = v.reshape(-1, 3)[idx]
    norm = np.empty(count * 3, dtype="f")
    tris.foreach_get("normal", norm)
    colors = np.zeros((len(mesh.materials), 4), dtype="f")
    for i, m in enumerate(mesh.materials):
        colors[i, :3] = np.power(m.diffuse_color[:3], 1 / 2.2)
        colors[i, 3] = types.get(m.name.split(":")[0], 0)
        if o.name.startswith(("Sukuna", "Jogo")):
            colors[i, 3] = (
                8 if m.name.startswith(("Eye", "Ink", "Iris", "Pupil")) else 7
            )
            if o.data.shape_keys is not None:
                colors[i, 3] = 9
    indices = np.empty(count, dtype=np.int32)
    tris.foreach_get("material_index", indices)
    matrices = (
        o.parent
        if o.parent
        and not o.animation_data
        and np.allclose(np.array(o.matrix_basis), np.eye(4))
        else o
    )
    if matrices not in joint:
        joint.append(matrices)
    k = joint.index(matrices)
    attr = np.column_stack(
        (norm.reshape(-1, 3), colors[indices], np.full(count, k, dtype="f"))
    )
    result = np.hstack([xyz, np.repeat(attr, 3, axis=0)])
    if o.name.startswith(("Sukuna", "Jogo")):
        normals = np.empty(3 * len(mesh.vertices), "f")
        mesh.vertices.foreach_get("normal", normals)
        result[:, 3:6] = normals.reshape((-1, 3))[idx]
    return result


for obj in scene.objects:
    if obj.type == "MESH":
        vids.append(extract(obj))
data["mesh"] = np.vstack(vids)
data["names"] = np.array([o.name for o in joint])
print(data["mesh"].shape, len(joint), flush=True)
assert len(joint) <= 128
samples = set()
spans = (
    SHOTS
    if not os.getenv("PILOT")
    else [shot for shot in SHOTS if shot[0] in [0, 16715, 16765, 16888, 16933]]
)
for a, b, env, n in spans:
    samples.update(
        range(
            a,
            b,
            5 if b - a < 100 or env in ("night", "meteor") or 15768 <= a < 17060 else 8,
        )
    )
    samples.add(b - 1)
data["frames"] = np.array(sorted(samples))
out = []
for i in data["frames"]:
    scene.frame_set(int(i) + 1)
    out.append([o.matrix_world.copy() for o in joint + [cam]])
    pose[i] = cam.data.lens
data["poses"] = np.array(out, dtype="f")
data["lens"] = np.array(list(pose.values()), dtype="f")
np.savez(
    BASE
    / "work"
    / ("pilot.npz" if os.getenv("PILOT") else os.getenv("CACHE", "full") + ".npz"),
    **data,
)
print("Exported", len(samples), "poses,", len(vids), "meshes")
