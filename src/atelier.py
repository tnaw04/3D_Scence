"""Loft and tapered brush primitives. Coordinates in mm, output in metres."""

import bpy
import numpy as np
from math import cos, sin, pi, tau, sqrt
from mathutils import Vector as V
from hero_actors import spline

INK = "1a1323"
SKIN = "ffceac"
SHADE = "b86559"
GOLD = "eabe64"
# deep, shadow, local, highlight
RAMP = {
    SKIN: ("9b4650", "da8774", "ffceac", "ffe0bc"),
    "ef958e": ("612442", "ba4858", "ef958e", "ffc8aa"),
    "cb636c": ("40192e", "80334b", "cb636c", "ffada0"),
    "48263b": ("160f20", "2a162b", "48263b", "813448"),
    GOLD: ("6b322d", "ad6135", "eabe64", "fff3b7"),
}


def linear(code):
    v = np.array(list(bytes.fromhex(code))) / 255
    return np.where(v < 0.04045, v / 12.92, ((v + 0.055) / 1.055) ** 2.4)


def mat(code):
    m = bpy.data.materials.get("Pigment " + code)
    if not m:
        m = bpy.data.materials.new("Pigment " + code)
        m.diffuse_color = (*linear(code), 1.0)
        m.use_nodes = True
        nodes = m.node_tree.nodes
        nodes.clear()
        attr = nodes.new("ShaderNodeVertexColor")
        attr.layer_name = "Cel"
        attr.location = (-420, 0)
        em = nodes.new("ShaderNodeEmission")
        em.location = (-150, 0)
        out = nodes.new("ShaderNodeOutputMaterial")
        out.location = (60, 0)
        m.node_tree.links.new(attr.outputs[0], em.inputs[0])
        m.node_tree.links.new(em.outputs[0], out.inputs[0])
    return m


class Piece:
    def __init__(self, name):
        self.name = name
        self.v = []
        self.f = []
        self.c = []

    def shell(self, rings, c, loop=True, cap=False):
        n = len(rings[0])
        base = len(self.v)
        for j, row in enumerate(rings):
            start = len(self.v)
            self.v.extend(row)
            if not j:
                continue
            for i in range(n if loop else n - 1):
                k = (i + 1) % n
                self.f.append((start + i - n, start + k - n, start + k, start + i))
                self.c.append(c(i, j) if callable(c) else c)
        if cap:
            self.f.extend(
                [tuple(reversed(range(base, base + n))), tuple(range(start, start + n))]
            )
            self.c.extend([c(0, 1) if callable(c) else c] * 2)

    def tube(self, pts, r, c=INK, n=8, steps=3):
        if isinstance(r, (int, float)):
            r = [r] * len(pts)
        a = list(spline([(*p, w) for p, w in zip(pts, r)], steps))
        path = [V(p[:3]) for p in a]
        rows = []
        for j, p in enumerate(path):
            d = (path[min(len(path) - 1, j + 1)] - path[max(j - 1, 0)]).normalized()
            if not j:
                u = d.orthogonal().normalized()
            u = (u - d * u.dot(d)).normalized()
            v = d.cross(u)
            rows.append(
                [
                    p
                    + max(0.035, a[j][3])
                    * (u * cos(tau * i / n) + v * sin(tau * i / n))
                    for i in range(n)
                ]
            )
        self.shell(rows, c, cap=True)

    def oval(self, pos, size, c, n=24, h=14):
        rows = []
        for j in range(h + 1):
            el = (j / h - 0.5) * (pi - 0.015)
            rows.append(
                [
                    V(pos)
                    + V(
                        (
                            size[0] * sin(i * tau / n) * cos(el),
                            -size[1] * cos(i * tau / n) * cos(el),
                            size[2] * sin(el),
                        )
                    )
                    for i in range(n)
                ]
            )
        self.shell(rows, c, cap=True)

    def done(self):
        m = bpy.data.meshes.new(self.name)
        m.from_pydata(
            [(x * 0.001, y * 0.001, z * 0.001) for x, y, z in self.v], [], self.f
        )
        idx = {k: i for i, k in enumerate(dict.fromkeys(self.c))}
        for code in idx:
            m.materials.append(mat(code))
        m.polygons.foreach_set("material_index", [idx[c] for c in self.c])
        m.polygons.foreach_set("use_smooth", [True] * len(self.f))
        m.update()
        ob = bpy.data.objects.new(self.name, m)
        bpy.context.collection.objects.link(ob)
        self.paint(m, idx)
        return ob

    def paint(self, m, index):
        # Hard shadow groups and a cool second bounce are stored per face corner.
        ids = np.empty(len(m.loops), "i")
        m.loops.foreach_get("vertex_index", ids)
        norm = np.empty(3 * len(m.vertices), "f")
        m.vertices.foreach_get("normal", norm)
        n = norm.reshape((-1, 3))[ids]
        pos = np.asarray(self.v)[ids]
        x, y, z = pos.T
        lit = n @ np.array([-0.54, -0.59, 0.60])
        colors = np.repeat(
            np.array([index[c] for c in self.c]), [len(f) for f in self.f]
        )
        if self.name == "Face":
            lit = 0.68 * lit + 0.19 * np.clip((58 - x) / 58.0, -0.8, 1.0)
            lit -= np.clip((z - 1710) / 24, 0, 0.37)
        if self.name == "Throat":
            lit -= np.clip((z - 1540) / 53, 0, 0.78)
        if self.name not in ("Face", "Eyes", "Marks", "Ears", "Lips", "Throat"):
            lit = np.maximum(lit, 0.98 * (n @ np.array([0.42, 0.74, 0.21])) - 0.59)
            if self.name == "Tunic":
                lit -= np.clip((z - 1325) / 140, 0, 0.62)
        pal = np.array([[*map(linear, RAMP.get(c, (c,) * 4))] for c in index])
        rgb = pal[colors, 0].copy()
        for i, edge in enumerate((-0.48, 0.095, 0.79)):
            mix = np.clip((lit - edge) / 0.13 + 0.5, 0, 1)
            rgb += (pal[colors, i + 1] - pal[colors, i]) * (mix * mix * (3 - 2 * mix))[
                :, None
            ]
        rgba = np.column_stack((rgb, np.ones(len(ids)))).astype("f")
        attr = m.color_attributes.new(name="Cel", domain="CORNER", type="BYTE_COLOR")
        attr.data.foreach_set("color", rgba.ravel())
        m.color_attributes.active_color = attr
        m.update()
