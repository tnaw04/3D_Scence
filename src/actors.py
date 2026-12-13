"""Rigid, layered cel character meshes. Authoring dimensions in millimetres."""

import bpy
from math import sin, cos, pi, sqrt
from mathutils import Vector as V
from random import Random
from collections import defaultdict

INK = "Ink.15101c"
EYE = "Eye.fff2df"
RED = "Eye.b21e29"
GOLD = "Brass.d99839"
COAT = "Uniform.22233b"
DARK = "Shadow.131528"
LIT = "Selvage.3e405f"
HOOD = "Hood.b22238"
FOLD = "Fold.691732"
SCARF = "Scarf.e9d9b9"
CLOAK = "Cloak.e7ab35"
SPOT = "Spots.38212b"
CRATER = "Crater.442836"


def material(key):
    m = bpy.data.materials.get(key)
    if not m:
        m = bpy.data.materials.new(key)

        def linear(c):
            x = c / 255
            return x / 12.92 if x < 0.04045 else ((x + 0.055) / 1.055) ** 2.4

        m.diffuse_color = (*map(linear, bytes.fromhex(key.split(".")[-1])), 1)
    return m


def obj(name, data, parent=None):
    o = bpy.data.objects.new(name, data)
    bpy.context.collection.objects.link(o)
    o.parent = parent
    if data is None:
        o.empty_display_size = 0.032
    return o


class Actor:
    def __init__(self, name):
        self.name = name
        self.s = name == "Sukuna"
        self.skin = "Skin.e6aa8b" if self.s else "Ash.b6bdc5"
        self.shade = "SkinShadow.a66259" if self.s else "AshShadow.77768c"
        self.root = obj(name, None)
        self.pos = {None: V()}
        self.j = {}
        self.parents = {}
        self.meshes = defaultdict(lambda: ([], []))
        self.rng = Random(48)

    def pivot(self, key, parent, x, y, z):
        self.pos[key] = V((x, y, z))
        self.parents[key] = parent
        o = self.j[key] = obj(
            self.name + "." + key, None, self.j.get(parent, self.root)
        )
        o.location = (self.pos[key] - self.pos[parent]) * 0.001
        o.rotation_mode = "XYZ"

    def finish(self):
        for (key, color), (verts, faces) in self.meshes.items():
            label = self.name + "." + key + "." + color
            m = bpy.data.meshes.new(label)
            m.from_pydata([(V(v) - self.pos[key]) * 0.001 for v in verts], [], faces)
            m.materials.append(material(color))
            m.update()
            obj(label, m, self.j[key])
        arm = bpy.data.armatures.new(self.name + ".Skeleton")
        rig = obj(arm.name, arm, self.root)
        bpy.context.view_layer.objects.active = rig
        bpy.ops.object.mode_set(mode="EDIT")
        for key, parent in self.parents.items():
            b = arm.edit_bones.new(key)
            b.head = self.pos[key] * 0.001
            children = [k for k, p in self.parents.items() if p == key]
            b.tail = (
                self.pos[children[0]] * 0.001 if children else b.head + V((0, 0, -0.04))
            )
            if parent:
                b.parent = arm.edit_bones[parent]
        bpy.ops.object.mode_set(mode="OBJECT")
        bpy.context.view_layer.update()
        for key, ctrl in self.j.items():
            bone = rig.pose.bones[key]
            # Bone +Y follows its tail. Preserve that alignment under the XYZ controls.
            ref = obj(ctrl.name + ".Basis", None, ctrl)
            ref.matrix_basis = (
                bone.bone.matrix_local.to_quaternion().to_matrix().to_4x4()
            )
            ref.empty_display_size = 0.004
            bone.constraints.new("COPY_TRANSFORMS").target = ref
        bpy.context.view_layer.update()
        return self.root, self.j

    def surface(self, key, color, rings):
        verts, faces = self.meshes[key, color]
        start = len(verts)
        n = len(rings[0])
        faces.append(tuple(reversed(range(start, start + n))))
        for i, ring in enumerate(rings):
            off = len(verts)
            verts.extend(ring)
            if i:
                for a in range(n):
                    b = (a + 1) % n
                    faces.append((off - n + a, off - n + b, off + b, off + a))
        faces.append(tuple(range(off, off + n)))

    def loft(self, k, c, rows, n=18, fold=0):
        rings = []
        for z, x, y, w, d in rows:
            ring = []
            for i in range(n):
                a = 2 * pi * i / n
                r = 1 + fold * (sin(7 * a + z * 0.006) + 0.6 * cos(11 * a - z * 0.009))
                ring.append((x + w * r * sin(a), y - d * r * cos(a), z))
            rings.append(ring)
        self.surface(k, c, rings)

    def oval(self, k, c, x, y, z, w, d, h, n=14):
        rows = []
        for i in range(n // 2 + 1):
            a = (i / (n // 2) - 0.5) * 3.08
            rows.append((z + h * sin(a), x, y, w * cos(a), d * cos(a)))
        self.loft(k, c, rows, n)

    def stroke(self, k, c, pts, r=1, n=6):
        p = list(map(V, pts))
        rings = []
        normal = None
        for i, v in enumerate(p):
            t = (p[min(i + 1, len(p) - 1)] - p[max(i - 1, 0)]).normalized()
            u = (
                t.orthogonal().normalized()
                if normal is None
                else normal.cross(t).normalized()
            )
            normal = t.cross(u)
            radius = r[i] if isinstance(r, (tuple, list)) else r
            rings.append(
                [
                    v
                    + radius * (cos(2 * pi * j / n) * u + sin(2 * pi * j / n) * normal)
                    for j in range(n)
                ]
            )
        self.surface(k, c, rings)

    def body(self):
        s = self.s
        p = self.pivot
        o = self.oval
        l = self.loft
        t = self.stroke
        p("hips", None, 0, 0, 970 if s else 720)
        p("chest", "hips", 0, 0, 1080 if s else 820)
        p("head", "chest", 0, 0, 1520 if s else 1090)
        p("jaw", "head", 0, -44, 1596 if s else 1159)
        o("hips", DARK, 0, 0, 985 if s else 705, 173, 112, 130)
        k = "chest"
        if s:
            l(
                k,
                COAT,
                [
                    (930, 0, 0, 177, 120),
                    (955, 0, 0, 190, 117),
                    (1010, 0, 0, 172, 115),
                    (1030, 0, -7, 182, 113),
                    (1100, 0, 0, 155, 101),
                    (1180, 0, 0, 171, 110),
                    (1340, 0, -6, 204, 128),
                    (1445, 0, 0, 219, 104),
                    (1485, 0, 0, 168, 87),
                    (1510, 0, 0, 83, 69),
                ],
                34,
                0.035,
            )
            for i in range(4):
                z = 1032 + i * 24
                t(
                    k,
                    DARK,
                    [
                        (-146, -70, z + 17),
                        (-70, -107, z + 6),
                        (34, -115, z),
                        (144, -58, z + 46),
                    ],
                    [1, 7, 4, 1],
                )
            t(
                k,
                DARK,
                [
                    (0, -123, 942),
                    (5, -117, 1040),
                    (1, -106, 1100),
                    (0, -117, 1200),
                    (2, -136, 1340),
                    (0, -125, 1440),
                ],
                2,
            )
            for z, y in [(1190, -116), (1355, -136)]:
                o(k, GOLD, 12, y, z, 9, 5, 9)
            o(k, COAT, 0, 85, 1450, 233, 132, 105, 22)
            o(k, FOLD, 0, 52, 1510, 173, 139, 94, 22)
            l(
                k,
                HOOD,
                [
                    (1412, 0, -29, 94, 95),
                    (1452, 0, -15, 161, 138),
                    (1504, 0, 0, 164, 153),
                    (1547, 0, 0, 136, 128),
                    (1556, 0, 0, 90, 87),
                ],
                32,
                0.035,
            )
            for i in range(3):
                z = 1440 + i * 36
                t(
                    k,
                    FOLD,
                    [
                        (-126, -47, z + 19),
                        (-65, -144, z + 10),
                        (0, -154, z),
                        (80, -134, z + 15),
                        (124, -47, z + 21),
                    ],
                    [1, 6, 5, 6, 1],
                )
                o(k, GOLD, -17, -154, z + 18, 10, 5, 8)
        else:
            l(
                k,
                DARK,
                [
                    (704, 0, 0, 154, 110),
                    (927, 0, 0, 184, 112),
                    (1040, 0, 0, 195, 114),
                    (1105, 0, 0, 115, 99),
                ],
            )
            rows = [
                (704, 321, 179),
                (736, 316, 177),
                (888, 309, 170),
                (1020, 296, 163),
                (1085, 238, 147),
                (1112, 123, 118),
            ]
            l(k, CLOAK, [(z, 0, 0, w, d) for z, w, d in rows], 96, 0.034)

            # Paint irregular discs on the same folded surface, a little proud.
            def patch(a, z):
                w, d = next(
                    (w + (u - w) * (z - h) / (g - h), d + (v - d) * (z - h) / (g - h))
                    for (h, w, d), (g, u, v) in zip(rows, rows[1:])
                    if h <= z <= g
                )
                f = 1.014 + 0.034 * (
                    sin(7 * a + z * 0.006) + 0.6 * cos(11 * a - z * 0.009)
                )
                return w * f * sin(a), -d * f * cos(a), z

            verts, faces = self.meshes[k, SPOT]
            for i in range(6):
                for j in range(14 - i):
                    a = (
                        (j + self.rng.uniform(-0.32, 0.32) + 0.53 * i)
                        * 2
                        * pi
                        / (14 - i)
                    )
                    z = 745 + i * 57 + self.rng.uniform(-8, 8)
                    r = self.rng.uniform(8, 28)
                    start = len(verts)
                    verts.append(patch(a, z))
                    for b in range(16):
                        theta = b * pi / 8
                        radius = r * (
                            1 + 0.18 * sin(3 * theta + a) + 0.09 * cos(5 * theta - z)
                        )
                        verts.append(
                            patch(
                                a + cos(theta) * radius / 201,
                                z + sin(theta) * radius * 0.9,
                            )
                        )
                        faces.append((start, start + 1 + b, start + 1 + (b + 1) % 16))
            for i in range(3):
                o(k, SCARF, 0, -13 - i * 6, 1016 + i * 37, 235 - i * 12, 188, 53, 32)
                pts = []
                for j in range(17):
                    a = (j - 8) * 0.145
                    pts.append(
                        (
                            (235 - i * 12) * sin(a),
                            -13 - i * 6 - 188 * cos(a),
                            1016 + i * 37 + 9 * sin(4 * a + i),
                        )
                    )
                t(
                    k,
                    "ClothShadow.b48d75",
                    pts,
                    [0.2 + sin(pi * j / 16) * 2 for j in range(17)],
                )
        for sign, side in [(1, ".L"), (-1, ".R")]:
            x = sign * (100 if s else 94)
            a, b, c = "thigh" + side, "shin" + side, "foot" + side
            p(a, "hips", x, 0, 957 if s else 720)
            knee = 529 if s else 400
            p(b, a, x, 0, knee)
            p(c, b, x, 0, 90)
            l(
                a,
                COAT,
                [
                    (knee - 53, x, 0, 61, 68),
                    (knee, x, 0, 84, 86),
                    (knee + 70, x, 0, 80, 89),
                    (knee + 163, x, 0, 98, 99),
                    (self.pos[a].z, x, 0, 99, 110),
                    (self.pos[a].z + 57, x, 0, 72, 85),
                ],
                26,
                0.06,
            )
            l(
                b,
                COAT,
                [
                    (105, x, 0, 54, 61),
                    (149, x, 0, 69, 74),
                    (167, x, -6, 57, 62),
                    (197, x, 0, 75, 70),
                    (knee - 87, x, 7, 82, 84),
                    (knee - 22, x, 0, 90, 83),
                    (knee + 46, x, 0, 60, 67),
                ],
                26,
                0.07,
            )
            shoe = "Shoes.953236" if s else DARK
            l(
                c,
                INK,
                [(0, x, -48, 68, 128), (19, x, -48, 71, 131), (30, x, -48, 67, 127)],
            )
            l(
                c,
                shoe,
                [
                    (21, x, -48, 67, 125),
                    (45, x, -47, 66, 124),
                    (64, x, -36, 66, 115),
                    (92, x, 0, 58, 71),
                    (153, x, 0, 58, 61),
                ],
            )
            for i in range(3):
                t(
                    c,
                    INK,
                    [
                        (x - 38, -91 + 9 * i, 64 + i * 9),
                        (x, -105 + 11 * i, 73 + i * 9),
                        (x + 38, -91 + 9 * i, 64 + i * 9),
                    ],
                    4,
                )
            self.arm(sign, side)

    def arm(self, sign, side):
        s = self.s
        x = sign * (217 if s else 200)
        a, b, c = "upper" + side, "lower" + side, "hand" + side
        shoulder, elbow, wrist = (1450, 1135, 855) if s else (1030, 785, 550)
        self.pivot(a, "chest", x, 0, shoulder)
        self.pivot(b, a, x, 0, elbow)
        self.pivot(c, b, x, 0, wrist)
        self.loft(
            a,
            COAT if s else DARK,
            [
                (elbow - 43, x, 0, 55, 61),
                (elbow, x, 0, 83, 88),
                (elbow + 38, x, 0, 76, 77),
                (elbow + 62, x, 0, 88, 86),
                (shoulder - 75, x, 0, 80, 82),
                (shoulder, x, 0, 78, 84),
                (shoulder + 43, x - sign * 8, 0, 58, 66),
                (shoulder + 64, x - sign * 22, 0, 20, 30),
            ]
            if s
            else [
                (elbow - 32, x, 0, 38, 43),
                (elbow, x, 0, 65, 67),
                (elbow + 105, x, 0, 61, 60),
                (shoulder - 50, x, 0, 51, 48),
                (shoulder, x, 0, 44, 39),
                (shoulder + 28, x - sign * 12, 0, 27, 23),
                (shoulder + 41, x - sign * 26, 0, 13, 12),
            ],
            26,
            0.054,
        )
        self.loft(
            b,
            self.skin,
            [
                (wrist - 22, x, 0, 24, 30),
                (wrist + 29, x, 0, 29, 34),
                (elbow - 95, x, 0, 45, 51),
                (elbow - 47, x, 0, 51, 53),
                (elbow, x, 0, 42, 44),
                (elbow + 33, x, 0, 17, 20),
            ],
        )
        if s:
            self.loft(
                b,
                COAT,
                [
                    (elbow - 92, x, 0, 64, 65),
                    (elbow - 70, x, 0, 87, 81),
                    (elbow - 52, x, 0, 73, 72),
                    (elbow - 31, x, 0, 86, 89),
                    (elbow + 23, x, 0, 68, 71),
                    (elbow + 56, x, 0, 48, 45),
                ],
                26,
                0.07,
            )
            self.loft(
                b,
                LIT,
                [
                    (elbow - 91, x, 0, 62, 65),
                    (elbow - 82, x, 0, 77, 75),
                    (elbow - 74, x, 0, 80, 76),
                ],
                24,
                0.06,
            )
            for z in (wrist + 24, wrist + 47):
                self.loft(b, INK, [(z, x, 0, 33, 38), (z + 12, x, 0, 35, 40)])
        self.loft(
            c,
            self.skin,
            [
                (wrist - 106, x, 0, 12, 38),
                (wrist - 89, x, 0, 23, 47),
                (wrist - 55, x, 0, 29, 46),
                (wrist - 9, x, 0, 26, 34),
                (wrist + 16, x, 0, 23, 29),
            ],
        )
        for i, (name, size) in enumerate(
            zip(("index", "middle", "ring", "pinky", "thumb"), (82, 89, 81, 63, 63))
        ):
            k = name + side
            y = (i - 1.5) * 22 if i < 4 else -34
            z = wrist - (99 if s else 90) if i < 4 else wrist - 42
            self.pivot(k, c, x, y, z)
            delta = (i - 1.5) * 3 if i < 4 else -32
            curve = 11 if i < 4 else 28
            pts = [
                (x - sign * curve * f * f, y + delta * f, z - size * f)
                for f in (0, 0.48, 0.77, 1)
            ]
            self.stroke(k, self.skin, pts, [12, 11, 10, 8], 10)
            for j, (u, v, w) in enumerate(pts):
                self.oval(k, self.skin, u, v, w, 11 - j, 11 - j, 11 - j, 8)
                if j in (1, 2):
                    self.stroke(
                        k,
                        self.shade,
                        [
                            (u + sign * 9, v - 7, w),
                            (u + sign * 11, v, w + 2),
                            (u + sign * 9, v + 7, w),
                        ],
                        [0.3, 1, 0.3],
                    )
            self.oval(k, INK if s else self.shade, u + sign * 9, v, w + 6, 3, 6, 10, 10)

    def face(self):
        s = self.s
        o = self.oval
        t = self.stroke
        k = "head"
        rows = (
            [
                (1548, 0, -53, 18, 28),
                (1560, 0, -41, 43, 51),
                (1582, 0, -21, 70, 80),
                (1610, 0, -9, 85, 95),
                (1640, 0, 0, 98, 107),
                (1670, 0, 0, 99, 106),
                (1715, 0, 3, 98, 109),
                (1754, 0, 6, 90, 99),
                (1790, 0, 9, 59, 69),
                (1804, 0, 9, 14, 19),
            ]
            if s
            else [
                (1100, 0, -57, 55, 67),
                (1135, 0, -35, 101, 113),
                (1170, 0, -15, 124, 143),
                (1240, 0, 0, 150, 165),
                (1310, 0, 4, 153, 170),
                (1360, 0, 6, 133, 142),
                (1400, 0, 5, 96, 110),
                (1420, 0, 5, 80, 83),
            ]
        )
        self.loft(k, self.skin, rows, 48)

        def front(x, z):
            for (z0, _, y0, w0, d0), (z1, _, y1, w1, d1) in zip(rows, rows[1:]):
                if z0 <= z <= z1:
                    f = (z - z0) / (z1 - z0)
                    w = w0 + f * (w1 - w0)
                    return (
                        y0
                        + f * (y1 - y0)
                        - (d0 + f * (d1 - d0)) * sqrt(max(0, 1 - (x / w) ** 2))
                    )
            raise ValueError(z)

        def line(points, r=1, c=INK, offset=1, joint=k):
            t(joint, c, [(x, front(x, z) - offset, z) for x, z in points], r)

        def lens(x1, x2, top, bottom, c, depth, bulge=0, joint=k):
            verts, faces = self.meshes[joint, c]
            for i in range(25):
                f = i / 24
                x = x1 + f * (x2 - x1)
                for j in range(9):
                    g = j / 8
                    z = bottom(f) * (1 - g) + top(f) * g
                    y = front(x, z) - depth - bulge * sin(pi * f) * sin(pi * g)
                    if joint == "jaw" and c == self.skin:
                        y += 4.6 * (1 - g) ** 12
                    a = len(verts)
                    verts.append((x, y, z))
                    if i and j:
                        faces.append(
                            (a - 10, a - 1, a, a - 9)
                            if x2 > x1
                            else (a - 10, a - 9, a, a - 1)
                        )

        def mouth(left, right, upper, lower, travel):
            # The lower lip occludes the recessed opening and reveals it on rotation.
            lens(
                left,
                right,
                upper,
                lambda f: lower(f) - travel * sin(pi * f) ** 0.48,
                INK,
                1.1,
            )
            lens(
                left,
                right,
                lower,
                lambda f: lower(f) - (travel + 4) * sin(pi * f) ** 0.46,
                self.skin,
                3.6,
                joint="jaw",
            )
            seam = []
            for j in range(25):
                f = j / 24
                x = left + (right - left) * f
                z = lower(f)
                seam.append((x, front(x, z) - 3.8, z))
            t("jaw", INK, seam[4:-4], [0.1 + sin(pi * j / 16) * 0.9 for j in range(17)])
            if s:
                lens(
                    -37,
                    40,
                    lambda f: lower(0.08 + 0.82 * f) + 2.4 * sin(pi * f),
                    lambda f: lower(0.08 + 0.82 * f) + 0.3,
                    EYE,
                    3.3,
                    joint="jaw",
                )

        if s:
            o("chest", self.skin, 0, 0, 1557, 61, 63, 77)
            self.loft(
                k,
                self.skin,
                [
                    (1627, 0, -106, 5, 6),
                    (1632, 0, -107, 13, 10),
                    (1638, 0, -109, 9, 17),
                    (1650, 0, -105, 6, 12),
                    (1675, 0, -102, 6, 5),
                ],
            )
            for a in (-1, 1):
                o(k, self.skin, 99 * a, 0, 1633, 16, 17, 32)
                o(k, self.shade, 104 * a, -10, 1634, 9, 10, 20)
                t(
                    k,
                    INK,
                    [
                        (99 * a, -16, 1640),
                        (108 * a, -21, 1646),
                        (108 * a, -20, 1635),
                        (101 * a, -17, 1624),
                    ],
                    [0.3, 1, 1, 0.3],
                )
                t(
                    k,
                    INK,
                    [
                        (0, -120, 1648),
                        (6 * a, -117, 1647),
                        (13 * a, -108, 1641),
                        (30 * a, -102, 1640),
                    ],
                    [3.1, 3, 1.5, 0.1],
                )
                t(
                    k,
                    INK,
                    [(4 * a, -122, 1636), (6 * a, -118, 1630), (9 * a, -114, 1629)],
                    [0.2, 1.2, 0.2],
                )

                def mark(points, r=1, depth=1.7, c=INK):
                    line([(a * x, z) for x, z in points], r, c, depth)

                lens(
                    16 * a,
                    73 * a,
                    lambda f: 1655 + 9 * f + 12 * sin(pi * f),
                    lambda f: 1655 + 9 * f - 7 * sin(pi * f),
                    EYE,
                    2,
                    4,
                )
                mark(
                    [
                        (13, 1652),
                        (24, 1662),
                        (36, 1668),
                        (51, 1672),
                        (62, 1671),
                        (76, 1663),
                    ],
                    [0.3, 1.3, 2, 2.2, 1.9, 0.3],
                    4,
                )
                mark(
                    [(18, 1655), (36, 1651), (51, 1654), (70, 1662)],
                    [0.2, 0.8, 1, 0.3],
                    3,
                )
                mark([(9, 1664), (28, 1675), (53, 1684), (80, 1681)], [1, 3, 2, 0.2], 2)
                mark([(6, 1682), (10, 1670), (16, 1667)], [0.2, 1, 0.2])
                mark([(13, 1673), (39, 1680), (57, 1681)], [0.1, 0.7, 0.1])
                mark([(65, 1653), (47, 1647), (23, 1650)], [0.2, 1, 0.1])
                mark(
                    [(29, 1646), (52, 1640), (73, 1645), (79, 1650)], [0.2, 0.8, 1, 0.2]
                )
                x = a * 40
                y = front(x, 1663) - 6
                for color, d, r in [(INK, 0, 8), (RED, 1, 6), (INK, 2, 3)]:
                    o(k, color, x, y - d, 1663, r, 3, r, 16)
                o(k, EYE, x - 2, y - 5, 1666, 1.7, 1, 1.7, 10)
                lens(
                    53 * a,
                    80 * a,
                    lambda f: 1635 + 11 * f + 3 * sin(pi * f),
                    lambda f: 1635 + 11 * f - 5 * sin(pi * f),
                    EYE,
                    1.6,
                )
                mark(
                    [(51, 1636), (64, 1639), (71, 1642), (82, 1649)],
                    [0.2, 1, 1, 0.3],
                    3,
                )
                mark(
                    [(51, 1635), (63, 1634), (74, 1639), (81, 1646)],
                    [0.2, 1.4, 1.3, 0.2],
                    3,
                )
                o(k, RED, 66 * a, front(66, 1637) - 3, 1637, 3, 2, 3, 10)
                mark([(3, 1682), (7, 1700), (15, 1704), (11, 1718)], [0.1, 3, 3, 0.1])
                mark(
                    [(44, 1633), (62, 1624), (75, 1625), (87, 1641)],
                    [0.2, 2.8, 4, 0.2],
                    2,
                )
                mark(
                    [
                        (72, 1625),
                        (81, 1612),
                        (75, 1596),
                        (63, 1575),
                        (34, 1565),
                        (18, 1567),
                    ],
                    [3, 4, 2.5, 2.2, 2, 0.1],
                    2,
                )
                mark([(81, 1613), (88, 1611)], [4, 0.2])
                mark([(8, 1556), (11, 1567)], [1, 2])
                mark([(16, 1559), (21, 1568)], [0.7, 2])
            line([(0, 1702), (0, 1710), (0, 1717)], [0.3, 3, 0.3])
            line([(0, 1553), (0, 1566)], [0.7, 2])

            def lip(f):
                return 1590 + f * 8 + 6 * sin(pi * f)

            mouth(-45, 49, lip, lambda f: lip(f) - 14 * sin(pi * f) ** 0.65, 8)
            lens(
                -41,
                44,
                lambda f: lip(f) - 1,
                lambda f: lip(f) - 1 - 10 * sin(pi * f) ** 0.68,
                EYE,
                3,
            )
            line(
                [
                    (-47, 1590),
                    (-39, 1590),
                    (-22, 1595),
                    (4, 1600),
                    (27, 1601),
                    (46, 1599),
                    (51, 1604),
                ],
                [0.2, 1, 1, 0.8, 1, 1, 0.1],
                offset=4,
            )
            for x in (-29, -17, -4, 10, 24, 35):
                z = lip((x + 41) / 85) - 1
                line([(x, z), (x + 1, z - 3)], [0.65, 0.1], self.shade, 4)
            line(
                [(-18, 1578), (4, 1579), (21, 1582)],
                [0.1, 1, 0.1],
                offset=4.7,
                joint="jaw",
            )
            self.hair()
        else:
            for a in (-1, 1):
                o(k, CRATER, 146 * a, 0, 1250, 28, 41, 43, 20)
                o(k, INK, 164 * a, 1, 1250, 12, 34, 35, 18)
                for i in range(3):
                    line(
                        [
                            (119 * a, 1237 + 8 * i),
                            (110 * a, 1223 + 6 * i),
                            (107 * a, 1207 + 4 * i),
                        ],
                        [0.2, 1, 0.1],
                        self.shade,
                    )
            lens(
                -82,
                82,
                lambda f: 1265 + 62 * sin(pi * f) ** 0.76,
                lambda f: 1265 - 43 * sin(pi * f) ** 0.86,
                EYE,
                2,
                17,
            )
            for height, exp in [(62, 0.76), (-43, 0.86)]:
                line(
                    [
                        (-82 + i * 8.2, 1265 + height * sin(pi * i / 20) ** exp)
                        for i in range(21)
                    ],
                    [
                        0.4 + sin(pi * i / 20) * (2.2 if height > 0 else 0.7)
                        for i in range(21)
                    ],
                    offset=3,
                )
            for i in range(3):
                line(
                    [
                        (-46 + 12 * i, 1224 - 8 * i),
                        (-18, 1216 - 6 * i),
                        (12, 1215 - 6 * i),
                        (43 - 7 * i, 1222 - 8 * i),
                    ],
                    [0.2, 1, 0.9, 0.2],
                    offset=1,
                )
            for c, d, r in [
                (INK, 0, 15),
                ("Eye.dd5b23", 1, 12),
                (RED, 2, 10),
                (INK, 3, 6),
            ]:
                o(k, c, 0, -184 - d, 1270, r, 3, r, 20)
            o(k, EYE, -4, -190, 1276, 3, 1, 3)
            mouth(
                -35,
                35,
                lambda f: 1156 + 10 * sin(pi * f),
                lambda f: 1156 - 3 * sin(pi * f),
                14,
            )
            line(
                [(-22, 1148), (0, 1146), (20, 1148)],
                [0.2, 1, 0.2],
                offset=4.7,
                joint="jaw",
            )
            self.loft(
                k,
                CRATER,
                [
                    (1353, 0, 6, 146, 157),
                    (1374, 0, 6, 146, 153),
                    (1410, 0, 9, 111, 119),
                    (1464, 0, 12, 87, 96),
                    (1478, 0, 12, 87, 95),
                ],
                36,
                0.012,
            )
            self.loft(k, INK, [(1477, 0, 12, 72, 78), (1480, 0, 12, 71, 77)], 32)
            for i in range(48):
                a = i * pi / 24
                z = self.rng.uniform(1330, 1360) + 11 * cos(a)
                r = self.rng.uniform(5, 17)
                o(k, CRATER, 145 * sin(a), 6 - 158 * cos(a), z, r, r, 1369 - z, 8)
            for i in range(19):
                a = i * pi * 2 / 19
                t(
                    k,
                    INK,
                    [
                        (143 * sin(a), 6 - 155 * cos(a), 1367),
                        (112 * sin(a + 0.04), 9 - 121 * cos(a + 0.04), 1409),
                        (88 * sin(a), 12 - 97 * cos(a), 1476),
                    ],
                    [0.3, 2, 1],
                )

    def hair(self):
        base = "HairShadow.904e5d"
        mid = "Hair.ce7e82"
        high = "HairLight.f3a19a"
        self.oval("head", base, 0, 35, 1710, 108, 92, 99, 22)
        self.oval("head", mid, 0, 8, 1762, 104, 111, 56, 22)
        for layer, (z, w, d, count) in enumerate(
            [
                (1675, 97, 105, 15),
                (1735, 98, 105, 21),
                (1760, 91, 106, 17),
                (1786, 54, 60, 12),
                (1796, 21, 25, 6),
            ]
        ):
            for i in range(count):
                a = 2 * pi * (i + 0.34 * layer) / count
                if not layer and cos(a) > 0.45:
                    continue
                r = self.rng.uniform
                start = V((w * sin(a), 6 - d * cos(a), z + r(-9, 8)))
                lift = [-39, 35 * cos(a) + 12, 27 + 16 * cos(a), 42, 52][layer]
                end = V(
                    (
                        (w + r(27, 55)) * sin(a + 0.13),
                        start.y + 22 - 34 * cos(a) + 20 * layer / 4,
                        min(1850, start.z + lift + r(-19, 19)),
                    )
                )
                if layer > 0 and cos(a) > 0.5:
                    end.y += 16
                bend = start.lerp(end, 0.45) + V((r(-6, 6), -9, 10))
                self.stroke(
                    "head",
                    base if layer == 0 else self.rng.choice((mid, mid, high)),
                    [start.lerp(V((0, 8, 1740)), 0.27), start, bend, end],
                    [10, 17, 12, 0.4],
                    7,
                )
                self.stroke(
                    "head",
                    base,
                    [start + V((0, -16, 0)), bend + V((0, -13, 0)), end],
                    [0.3, 1.3, 0.2],
                )


def build(name: str):
    if name not in ("Sukuna", "Jogo"):
        raise ValueError(name)
    actor = Actor(name)
    actor.body()
    actor.face()
    return actor.finish()
