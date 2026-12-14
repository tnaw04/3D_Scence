"""Neutral volumes in millimetres. Shared landmarks for the plain suit and costume."""

import bpy
from math import sin, cos, exp, tau
from mathutils import Vector as V
from atelier import Piece, spline

CLAY = "Plaster"
SIDES = ((1, "L"), (-1, "R"))


def plaster():
    m = bpy.data.materials.get(CLAY)
    if m is None:
        m = bpy.data.materials.new(CLAY)
        m.use_nodes = True
        m.diffuse_color = (0.53, 0.53, 0.53, 1)
        m.roughness = 0.74
        bs = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        bs.inputs["Base Color"].default_value = m.diffuse_color
        bs.inputs["Roughness"].default_value = m.roughness
    return m


class Form(Piece):
    """All colour and depth variation comes from the light falling on the form."""

    def loft(self, rows, field=None, n=64, steps=4):
        rings = []
        for z, cx, cy, w, d in spline(rows, steps):
            row = []
            for j in range(n):
                a = j * tau / n
                point = V((cx + w * sin(a), cy - d * cos(a), z))
                row.append(field(point, a) if field else point)
            rings.append(row)
        self.shell(rings, None, cap=True)

    def done(self):
        mesh = bpy.data.meshes.new(self.name)
        mesh.from_pydata([V(pt) * 0.001 for pt in self.v], [], self.f)
        mesh.validate()
        mesh.update()
        mesh.materials.append(plaster())
        mesh.polygons.foreach_set("use_smooth", [True] * len(mesh.polygons))
        ob = bpy.data.objects.new(self.name, mesh)
        bpy.context.collection.objects.link(ob)
        return ob


def fuse(ob, pitch, rounds):
    """Unify overlapping volumes into one sculptable manifold."""
    bpy.context.view_layer.objects.active = ob
    ob.select_set(True)
    ob.data.remesh_voxel_size = pitch * 0.001
    ob.data.use_remesh_fix_poles = True
    bpy.ops.object.voxel_remesh()
    mod = ob.modifiers.new("Blend forms", "SMOOTH")
    mod.iterations = rounds
    mod.factor = 0.92
    bpy.ops.object.modifier_apply(modifier=mod.name)
    if ob.name in ("Foundation", "Trousers"):
        zones = ob.vertex_groups.new(name="Blend")
        # Soften the surface where the sleeves and hip volumes merge.
        for vert in ob.data.vertices:
            x, y, z = vert.co * 1000
            w = max(
                exp(-(((z - 906) / 95) ** 2)),
                exp(-(((z - 1380) / 100) ** 2)) * min(1, abs(x) / 140),
            )
            if ob.name == "Trousers":
                w = exp(-(((z - 857) / 89) ** 2) - (x / 146) ** 4)
            if w > 0.02:
                zones.add([vert.index], w, "REPLACE")
        blend = ob.modifiers.new("Tailor", "SMOOTH")
        blend.vertex_group = zones.name
        blend.iterations = 180 if ob.name == "Trousers" else 74
        blend.factor = 0.93
        bpy.ops.object.modifier_apply(modifier=blend.name)
        ob.vertex_groups.remove(ob.vertex_groups["Blend"])
    ob.data.polygons.foreach_set("use_smooth", [True] * len(ob.data.polygons))
    ob.select_set(False)
    return ob


def torso(p):
    # One uninterrupted unitard, with the plane changes at the rib cage and hips.
    def field(pt, a):
        x, y, z = pt

        def ridge(z0, dz, cx, dx):
            return exp(-(((z - z0) / dz) ** 2) - ((abs(x) - cx) / dx) ** 2)

        if cos(a) > 0:
            y += (
                -17 * ridge(1340 + 0.11 * abs(x), 62, 80, 84)
                + 5 * ridge(1279 + 0.13 * abs(x), 13, 85, 78)
                - 5 * ridge(1200, 103, 46, 38)
                - 6 * ridge(1455 - 0.13 * abs(x), 9, 87, 57)
                + 5 * ridge(1446, 15, 0, 27)
                + 4 * ridge(1315, 135, 0, 12)
            ) * cos(a) ** 0.6
        else:
            y += (
                -7 * ridge(1275, 196, 0, 17)
                + 10 * ridge(1360 - 0.44 * abs(x), 82, 92, 56)
                + 8 * ridge(940, 100, 80, 65)
            ) * (-cos(a)) ** 0.7
        return V((x, y, z))

    p.loft(
        [
            (827, 0, 6, 34, 44),
            (854, 0, 13, 103, 78),
            (898, 0, 15, 146, 98),
            (945, 0, 11, 154, 102),
            (992, 0, 4, 145, 94),
            (1050, 0, 0, 131, 88),
            (1090, 0, 0, 127, 85),
            (1134, 0, 1, 134, 88),
            (1220, 0, 5, 160, 94),
            (1306, 0, 4, 181, 105),
            (1363, 0, 4, 192, 107),
            (1418, 0, 6, 206, 91),
            (1443, 0, 9, 190, 83),
            (1460, 0, 8, 134, 72),
            (1485, 0, 9, 91, 62),
            (1515, 0, 7, 61, 55),
            (1555, 0, 3, 54, 52),
            (1603, 0, 6, 57, 56),
            (1616, 0, 9, 47, 48),
        ],
        field,
        n=92,
    )


def limbs(p, s):
    def limb(rows):
        return [(z, s * x, y, w, d) for z, x, y, w, d in rows]

    def leg_plane(pt, a):
        x, y, z = pt
        shin = exp(-(((z - 315) / 133) ** 2))
        y -= max(0, cos(a)) ** 8 * (7 * exp(-(((z - 505) / 24) ** 2)) + 4 * shin)
        x += s * (3.2 * sin(a * s * 2) * shin - 3 * exp(-(((z - 557) / 51) ** 2)))
        return (x, y, z)

    p.loft(
        limb(
            [
                (68, 151, 8, 32, 37),
                (115, 150, 7, 35, 43),
                (172, 146, 7, 33, 40),
                (245, 141, 10, 42, 52),
                (321, 137, 9, 56, 63),
                (385, 133, 4, 59, 65),
                (435, 128, -7, 48, 54),
                (478, 124, -16, 45, 54),
                (512, 122, -19, 51, 60),
                (540, 119, -15, 53, 61),
                (596, 113, -13, 64, 77),
                (686, 103, -11, 74, 89),
                (771, 92, -5, 81, 102),
                (868, 78, 5, 84, 104),
                (932, 76, 6, 74, 94),
                (975, 72, 3, 49, 59),
            ]
        ),
        leg_plane,
        n=60,
    )
    # The elbow sits just behind the shoulder. Wrist and hand drift forward.
    p.loft(
        limb(
            [
                (908, 369, -55, 17, 22),
                (929, 364, -49, 23, 29),
                (948, 360, -44, 26, 32),
                (991, 347, -29, 29, 36),
                (1048, 329, -9, 37, 43),
                (1111, 307, 12, 45, 49),
                (1140, 297, 18, 43, 45),
                (1174, 286, 22, 36, 39),
                (1207, 277, 22, 42, 47),
                (1274, 252, 12, 51, 61),
                (1322, 235, 8, 52, 64),
                (1361, 217, 5, 61, 71),
                (1393, 203, 5, 63, 73),
                (1425, 193, 6, 56, 65),
                (1444, 186, 8, 42, 47),
                (1452, 163, 8, 20, 27),
            ]
        ),
        n=52,
    )


def foot(s, side):
    p = Form("Foot." + side)

    def angle(pt, a):
        x, y, z = pt
        return (s * 151 + 0.985 * x - s * 0.17 * y, y * 0.985 + s * x * 0.17, z)

    p.loft(
        [
            (0, 0, -42, 47, 116),
            (4, 0, -42, 51, 121),
            (16, 0, -42, 53, 123),
            (32, 0, -43, 53, 122),
            (49, 0, -40, 50, 116),
            (61, 0, -17, 45, 91),
            (77, 0, 2, 38, 65),
            (97, 0, 6, 35, 51),
            (125, 0, 8, 33, 42),
            (137, 0, 8, 32, 40),
        ],
        angle,
    )
    # Pin the sole at floor height even at spline extrema.
    p.v = [(x, y, max(0, z)) for x, y, z in p.v]
    p.done()


def hand(s, side):
    p = Form("Hand." + side)

    def neutral(u, v, z):
        # Half-pronated palm. The u axis runs across the knuckles.
        return V(
            (
                s * (366 + 0.27 * (922 - z) + 0.78 * u + 0.625 * v),
                -51 - 0.246 * (922 - z) + 0.625 * u - 0.78 * v,
                z,
            )
        )

    p.loft(
        [
            (831, 0, 0, 28, 12),
            (840, 0, 0, 43, 20),
            (860, 0, 0, 44, 21),
            (881, 0, 0, 41, 24),
            (901, 0, 0, 35, 22),
            (925, 0, 0, 30, 22),
            (951, 0, 0, 22, 13),
        ],
        lambda v, a: neutral(*v),
        n=40,
    )
    for j, length in enumerate((78, 86, 81, 64)):
        x = -32 + 21 * j
        z0 = 851 - (1, 0, 3, 8)[j]
        points = []
        for t in (0, 0.16, 0.40, 0.54, 0.76, 0.89, 0.97, 1.0):
            u = x + (j - 1.7) * 8 * t
            v = 1 + 7 * t - 39 * t * t - (3 * j) * t * t
            points.append(neutral(u, v, z0 - length * t))
        p.tube(
            points,
            [
                (11.7 - 0.44 * j) * f
                for f in (1.04, 1, 0.86, 0.95, 0.82, 0.77, 0.59, 0.12)
            ],
            None,
            14,
            3,
        )
    p.tube(
        [
            neutral(*pt)
            for pt in [
                (-16, -5, 909),
                (-28, -13, 889),
                (-39, -21, 867),
                (-49, -27, 848),
                (-54, -37, 830),
                (-54, -40, 822),
                (-53, -40, 819),
            ]
        ],
        [11, 20, 15, 13, 11, 8, 1],
        None,
        18,
        3,
    )
    return fuse(p.done(), 1.72, 5)


def body():
    p = Form("Foundation")
    torso(p)
    for s, side in SIDES:
        limbs(p, s)
    fuse(p.done(), 3.6, 18)
    for s, side in SIDES:
        hand(s, side)
        foot(s, side)


def skull():
    p = Form("Cranium")
    p.loft(
        [
            (1557, 0, -68, 9, 12),
            (1566, 0, -64, 29, 31),
            (1585, 0, -54, 54, 48),
            (1610, 0, -32, 73, 67),
            (1645, 0, -2, 87, 102),
            (1684, 0, 6, 91, 108),
            (1733, 0, 7, 86, 100),
            (1762, 0, 9, 72, 83),
            (1787, 0, 9, 41, 46),
            (1796, 0, 10, 5, 6),
        ]
    )
    p.done()
