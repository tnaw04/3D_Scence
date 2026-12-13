"""Architecture and scenery. All dimensions are in metres."""

from math import sin, cos, pi, tau
import random
from mathutils import Vector, Euler
import bpy
from functools import lru_cache


@lru_cache(None)
def material(code):
    kind, _, rgb = code.rpartition(":")
    col = [int(rgb[i : i + 2], 16) / 255 for i in (0, 2, 4)]
    linear = tuple(
        x / 12.92 if x < 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in col
    )
    mat = bpy.data.materials.new(code)
    mat.diffuse_color = (*linear, 1)
    if kind in ("glow", "lava", "fire", "sun", "spark", "sign"):
        mat.use_nodes = True
        shader = mat.node_tree.nodes.get("Principled BSDF")
        shader.inputs["Base Color"].default_value = (*linear, 1)
        shader.inputs["Emission Color"].default_value = (*linear, 1)
        shader.inputs["Emission Strength"].default_value = 2 if kind != "lava" else 0.65
    return mat


def link(obj, parent=None):
    (
        parent.users_collection[0] if parent else bpy.context.scene.collection
    ).objects.link(obj)
    obj.parent = parent
    return obj


def group(name, parent=None):
    o = bpy.data.objects.new(name, None)
    o.empty_display_size = 0.18
    if parent:
        return link(o, parent)
    coll = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(coll)
    coll.objects.link(o)
    return o


class Model:
    def __init__(self):
        self.v, self.f, self.codes = [], [], []

    def face(self, points, code):
        start = len(self.v)
        self.v.extend(points)
        self.f.append(tuple(range(start, len(self.v))))
        self.codes.append(code)

    def geom(self, vertices, faces, code):
        off = len(self.v)
        self.v.extend(vertices)
        self.f.extend(tuple(i + off for i in f) for f in faces)
        self.codes.extend([code] * len(faces))

    def box(self, p, size, code, rot=None):
        x, y, z = [d / 2 for d in size]
        v = [
            (-x, -y, -z),
            (x, -y, -z),
            (x, y, -z),
            (-x, y, -z),
            (-x, -y, z),
            (x, -y, z),
            (x, y, z),
            (-x, y, z),
        ]
        if rot:
            mat = Euler(rot).to_matrix()
            v = [mat @ Vector(q) for q in v]
        self.geom(
            [(a + p[0], b + p[1], c + p[2]) for a, b, c in v],
            (
                (3, 2, 1, 0),
                (4, 5, 6, 7),
                (0, 1, 5, 4),
                (2, 3, 7, 6),
                (3, 0, 4, 7),
                (1, 2, 6, 5),
            ),
            code,
        )

    def rod(self, a, b, r, code, end=None, n=7):
        d = Vector(b) - Vector(a)
        if d.length < 0.0001:
            return
        u = d.orthogonal().normalized()
        v = d.normalized().cross(u)
        coords = [
            Vector(p) + (u * cos(t * tau / n) + v * sin(t * tau / n)) * radius
            for p, radius in [(a, r), (b, end if end is not None else r)]
            for t in range(n)
        ]
        self.geom(
            coords,
            [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
            + [tuple(reversed(range(n))), tuple(range(n, 2 * n))],
            code,
        )

    def rock(self, p, size, code, rng, rough=0.25, n=7, levels=5):
        coords = []
        faces = []
        for j in range(levels + 1):
            a = pi * (j / levels - 0.5)
            for i in range(n):
                b = tau * (i + 0.36 * (j % 2)) / n
                r = 1 + rng.uniform(-rough, rough)
                coords.append(
                    (
                        p[0] + size[0] * cos(a) * cos(b) * r,
                        p[1] + size[1] * cos(a) * sin(b) * r,
                        p[2] + size[2] * sin(a) * r,
                    )
                )
                if j:
                    k = (j - 1) * n + i
                    l = (j - 1) * n + (i + 1) % n
                    faces.extend(((k, l, k + n), (l, l + n, k + n)))
        self.geom(coords, faces, code)

    def mesh(self, name, parent):
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata(self.v, [], self.f)
        index = {code: i for i, code in enumerate(dict.fromkeys(self.codes))}
        for code in index:
            mesh.materials.append(material(code))
        mesh.polygons.foreach_set(
            "material_index", [index[code] for code in self.codes]
        )
        mesh.update()
        return link(bpy.data.objects.new(name, mesh), parent)


def corridor():
    root = group("01 | Concourse")
    m = Model()
    m.box((0, 0, -0.15), (32, 26, 0.3), "102527")
    m.box((0, 4.9, 2), (31, 0.5, 5), "0a2020")
    m.box((0, 0, 3.18), (32, 18, 0.4), "183127")
    for i in range(-7, 8):
        x = i * 2.6
        for y in (1.8, 4.5):
            m.box((x, y, 1.45), (0.82, 0.96, 3.1), "102327")
            m.box((x, y - 0.49, 1.38), (0.5, 0.03, 2.76), "142e32")
            for side in (-1, 1):
                m.box((x + side * 0.32, y - 0.515, 1.5), (0.085, 0.04, 2.93), "0c1919")
            m.box((x + 0.22, y - 0.55, 1.57), (0.072, 0.03, 1.84), "glow:4cf9e0")
            m.box((x + 0.30, y - 0.56, 1.58), (0.022, 0.03, 1.86), "glow:3aa49c")
        for y in (-3.5, -0.6, 1.12, 3.5):
            m.box(((x + 1.30) * 1.51 - 1.30, y, 2.93), (1.93, 0.9, 0.15), "071918")
            m.box(
                ((x + 1.30) * 1.51 - 1.30, y, 2.84), (1.79, 0.74, 0.04), "glow:e7ff6e"
            )
            m.box(
                ((x + 1.30) * 1.51 - 1.30, y - 0.385, 2.83),
                (1.8, 0.05, 0.03),
                "glow:7caa34",
            )
        for s in (-1, 1):
            m.box((x + s * 1.08, 3.5, 1.31), (0.09, 0.3, 2.8), "0b1b1c")
            m.box((x + s * 0.60, 3.58, 1.83), (0.84, 0.15, 1.84), "0e2527")
        m.box((x, 3.33, 2.8), (2.7, 0.2, 0.11), "265151")
    for x in (-4, -1.74, 1.42, 4.15):
        m.rod((x, 0.5, 0), (x, 0.5, 1.13), 0.03, "29635f")
        m.rod((x, 0.5, 0.005), (x, 0.5, 0.05), 0.155, "182d2c")
        m.rod((x, 0.5, 1.05), (x, 0.5, 1.16), 0.05, "406466")
        if x in (-4, 1.42):
            ln = 2.26 if x == -4 else 2.73
            for j in range(34):
                u = j / 34
                m.rod(
                    (x + u * ln, 0.50, 1.07 - 0.35 * sin(u * pi)),
                    (x + (u + 1 / 34) * ln, 0.5, 1.07 - 0.35 * sin((u + 1 / 34) * pi)),
                    0.018,
                    "315353" if j % 2 else "030e11",
                )
    for x in range(-8, 9):
        m.box((x, 0, 0.001), (0.009, 14, 0.002), "243939")
        m.box((0, x, 0.001), (18, 0.008, 0.002), "203937")
    m.mesh("Turnstiles • fluorescent ceiling", root)
    return root


def tower(m, x, y, z, w, d, h, rng, hot=False, ruin=False):
    wall = rng.choice(
        ["151d32", "101929", "0d1422", "1c2c38", "192733", "121821"]
        if not hot
        else ["280e17", "38151a", "1a0e18", "220c11"]
    )
    m.box((x, y, z + h / 2), (w, d, h), wall)
    m.box(
        (x, y, z + h + 0.077),
        (w + 0.16, d + 0.16, 0.16),
        "202937" if not hot else "330d13",
    )
    nx, ny, nz = int(w / 1.6), int(d / 1.6), int(h / 2.65)
    lights = (
        ["sign:96beb6", "sign:84adb2", "sign:f2d291", "sign:377a7c"]
        if not hot
        else ["sign:fc7842", "sign:f53e14", "sign:ff9a25", "sign:981d13"]
    )
    panel = rng.choice(
        ["162437", "1d3341", "213946", "090f1a"]
        if not hot
        else ["531611", "251419", "5d1412"]
    )
    for sx, sy, n, width, depth in (
        (0, -1 if y >= 0 else 1, nx, w, d),
        (-1 if x > 0 else 1, 0, ny, d, w),
    ):
        for i in range(nz):
            zz = z + 1.4 + i * 2.65
            if zz > z + h - 0.4:
                break
            for j in range(n):
                p = ((j + 0.5) / n - 0.5) * width
                if ruin and rng.random() < 0.45:
                    continue
                a, b = (
                    x + (depth / 2 + 0.025) * sx + sy * p,
                    y + (depth / 2 + 0.025) * sy - sx * p,
                )
                shade = (
                    rng.choice(lights)
                    if rng.random() < (0.078 if not hot else 0.29)
                    else panel
                )
                u = width / n * 0.385
                m.face(
                    [
                        (a + sy * e * u, b - sx * e * u, zz + v * 0.7)
                        for e, v in ((-1, -1), (-1, 1), (1, 1), (1, -1))
                    ],
                    shade,
                )
        if rng.random() < 0.72:
            for j in range(0, n + 1, 2):
                p = (j / n - 0.5) * width
                m.box(
                    (
                        x + (depth / 2 + 0.05) * sx + sy * p,
                        y + (depth / 2 + 0.05) * sy - sx * p,
                        z + h * 0.5,
                    ),
                    (0.13, 0.13, h),
                    "141d27" if not hot else "1a0b15",
                )
    m.box((x + 0.5, y, z + h + 0.6), (w * 0.42, d * 0.46, 1.2), wall)
    if rng.random() < 0.55:
        m.rod((x, y, z + h), (x, y, z + h + 4), 0.08, wall, 0.02)
        m.box((x, y, z + h + 4), (0.12, 0.12, 0.14), "glow:ff2325")


def city():
    root = group("02 | Midnight • commercial district")
    rng = random.Random(128)
    m = Model()
    for side in (-1, 1):
        for i in range(-5, 6):
            for row in range(2):
                w = rng.uniform(8, 12)
                height = rng.uniform(18, 56) if row == 0 else rng.uniform(32, 83)
                tower(m, side * (8 + w / 2 + row * 14), i * 13, 0, w, 11.5, height, rng)
        for y in (-78, 78):
            for x in range(-40, 50, 12):
                tower(m, x, y, 0, 11, 10, rng.uniform(27, 65), rng)
    m.mesh("Rain glass • apartment towers", root)
    m = Model()
    m.box((0, 0, -0.18), (200, 240, 0.36), "111925")
    for s in (-1, 1):
        m.box((6.6 * s, 0, 0.07), (2.65, 160, 0.14), "26323f")
        m.box((5.23 * s, 0, 0.06), (0.11, 160, 0.12), "4c5961")
        m.box((4.7 * s, 0, 0.012), (0.07, 160, 0.018), "78838a")
        for i in range(-7, 8):
            y = i * 10 + 4
            m.rod((5.76 * s, y, 0), (5.76 * s, y, 5), 0.07, "121f2b")
            m.rod((5.76 * s, y, 5), (4.4 * s, y, 5.5), 0.045, "2c3947")
            m.box((4.28 * s, y, 5.45), (0.46, 0.18, 0.1), "glow:9febee")
            if i % 2:
                m.box((7.88 * s, y, 6.5), (0.55, 1.15, 6), "132539")
                for j in range(6):
                    m.box(
                        (7.59 * s, y, 4.26 + j * 0.83),
                        (0.06, 0.72, 0.65),
                        rng.choice(["sign:1890b8", "sign:b63e31", "sign:1c5359"]),
                    )
            for z in (4.4, 4.6, 5.05):
                for j in range(7):
                    t = j / 7
                    m.rod(
                        (s * 5.76, y + 10 * t, z - 0.42 * sin(t * pi)),
                        (
                            s * 5.76,
                            y + 10 * (t + 1 / 7),
                            z - 0.42 * sin((t + 1 / 7) * pi),
                        ),
                        0.014,
                        "050c16",
                        n=4,
                    )
    for y in range(-65, 66, 4):
        m.box((0, y, 0.014), (0.10, 1.94, 0.02), "998f7f")
    for y in (8, -15):
        for j in range(-7, 8):
            m.box((j * 0.69, y, 0.024), (0.38, 2.8, 0.018), "64727e")
    m.mesh("Street • power lines • crosswalk", root)
    return root


def ground(hot):
    root = group("04 | Molten crater" if hot else "03 | Ruptured slab")
    rng = random.Random(78)
    m = Model()
    for i in range(21):
        a = i * tau / 21
        x, y = 48 * cos(a), 48 * sin(a)
        tower(m, x, y, -3, 10.5, 11, rng.uniform(7, 37), rng, hot, True)
    m.mesh("Burnt towers" if hot else "Horizon", root)
    m = Model()
    m.box((0, 0, -0.64), (170, 170, 0.88), "lava:cb2706" if hot else "192438")
    codes = (
        ["210e17", "190e14", "301319", "130d16", "3e1815"]
        if hot
        else ["263347", "47536a", "131f2f", "3b485a", "19263b"]
    )
    m.rock((0, 0, -0.375), (3.5, 3.4, 0.392), codes[1], rng, 0.035, 27, 9)
    for _ in range(445):
        a = rng.random() * tau
        d = 2.85 + 42 * rng.random() ** 1.65
        x, y = d * cos(a), d * sin(a)
        f = 0.65 + d * 0.069
        z = rng.uniform(0.15, 0.88) * f
        if hot or d < 5:
            z *= 0.36
        if abs(x) < 1.5 or abs(y) < 1:
            z *= 0.25
        if hot:
            m.rock(
                (x, y, -0.21),
                (f * 1.15, f * 0.82, z),
                rng.choice(codes),
                rng,
                0.33,
                n=7,
                levels=4,
            )
        else:
            m.box(
                (x, y, z * 0.21 - 0.36),
                (f * 1.44, f * 1.38, z),
                rng.choice(codes),
                (rng.uniform(-0.45, 0.45), rng.uniform(-0.52, 0.52), a),
            )
    for i in range(420):
        a = rng.random() * tau
        r = rng.uniform(1, 14)
        z = rng.uniform(0.015, 0.11)
        m.rock(
            (r * cos(a), r * sin(a), 0.005),
            (z * 2, z, z * 0.7),
            rng.choice(codes),
            rng,
            0.4,
            n=5,
            levels=3,
        )
    m.mesh("Basalt • fragments", root)
    m = Model()
    for side in (-1, 1):
        for j in range(4):
            x = side * (6 + 2 * j)
            y = rng.uniform(6, 12)
            h = rng.uniform(3, 9)
            z = rng.uniform(-0.8, 0.8)
            m.box((x, y, h / 2), (0.45, 0.58, h), codes[2], (0.12, z * 0.24, 0.1))
            m.box((x, y, h - 0.45), (2.85, 0.55, 0.4), codes[3], (0.12, z * 0.4, 0.1))
            for t in range(5):
                m.rod(
                    (x + t * 0.06 - 0.2, y, h - 0.9),
                    (x + rng.random() * 0.5, y + 0.33, h + 0.4 + rng.random()),
                    0.022,
                    codes[0],
                )
    if not hot:
        for x in (-3, 3):
            for y in (2.5, 5):
                m.rod((x, y, -0.5), (x, y, 1.2), 0.044, "111423")
                for j in range(12):
                    m.rod(
                        (x, y + j * 0.19, -0.2), (x, y + j * 0.19, 1), 0.021, "0c1524"
                    )
            m.rod((x, 2.5, 1), (x, 5, 1), 0.036, "111423")
    m.mesh("Broken girders", root)
    return root


def forest():
    root = group("05 | Cedar valley")
    m = Model()
    rng = random.Random(199)
    m.box((0, 0, -0.23), (440, 410, 0.4), "53704d")
    for i in range(24):
        x = rng.uniform(-150, 150)
        h = rng.uniform(22, 64)
        y = rng.uniform(108, 162)
        m.rock((x, y, 0), (47, 35, h), "6b87a7", rng, 0.18, 10, 7)
        m.rock((x, y, h * 0.81), (24, 15, h * 0.32), "e3ecf7", rng, 0.24, 10, 4)
    for i in range(116):
        x, y = rng.uniform(-33, 33), rng.uniform(-9, 52)
        if abs(x) < 8 and y < 24:
            continue
        h = rng.uniform(10, 30)
        rad = rng.uniform(0.28, 0.83)
        m.rod((x, y, -0.26), (x + 0.13, y, h), rad, "3d443e", 0.08, n=10)
        for j in range(8):
            a = tau * rng.random()
            r = rng.uniform(1.1, 3.7)
            z = h * (0.46 + 0.53 * j / 8)
            p = (x + cos(a) * r, y + sin(a) * r, z)
            m.rod((x, y, z - 1), p, rad * 0.22, "3e4347", 0.018, n=5)
            m.rock(
                p,
                (2.28, 2.25, 1.72),
                rng.choice(["20574c", "326d4b", "58844c", "608d42", "a3b954"]),
                rng,
                0.38,
                6,
                4,
            )
    for i in range(65):
        x, y = rng.uniform(-15, 15), rng.uniform(1, 24)
        if abs(x) < 5.6 and y < 22:
            continue
        m.rock(
            (x, y, 0),
            (1.8, 1.5, rng.uniform(0.6, 1.85)),
            rng.choice(["365c3b", "659b4e", "689548", "356843"]),
            rng,
            0.42,
        )
    # Cliff overhangs in the last view and an open path through the cedars.
    for j in range(42):
        x = rng.uniform(7, 23)
        y = 14.5 + rng.uniform(-1.3, 1.6)
        size = rng.uniform(0.89, 3.01)
        z = rng.uniform(0.48, 4.01)
        m.rock(
            (x, y, z),
            (size, 1.88, 3.1 * size),
            rng.choice(["414253", "777685", "92898a", "5c5c6a"]),
            rng,
            0.18,
            8,
            7,
        )
        m.rock(
            (x, y - 1.89, z + 0.76), (size * 0.69, 0.31, 0.13), "69722c", rng, 0.5, 7, 5
        )
    for j in range(280):
        x, y = rng.uniform(-7.4, 7.4), rng.uniform(1, 22)
        m.rock(
            (x, y, -0.04),
            (0.47, 0.53, 0.11),
            rng.choice(["768048", "8a9553", "707744", "6f8252", "9e995a"]),
            rng,
            0.49,
            6,
            4,
        )
    for j in range(117):
        x, y = rng.uniform(-6, 6), rng.uniform(10, 21)
        m.rock(
            (x, y, -0.01),
            (0.31, 0.23, 0.088),
            rng.choice(["918577", "a3998d", "6f6d63", "a6a098"]),
            rng,
            0.5,
            6,
            3,
        )
    m.mesh("Mountain line • canopy", root)
    m = Model()
    m.rod((-5, 0.62, -0.6), (5, 0.25, 0.22), 0.62, "573d2a", 0.36, 14)
    m.rod((2, 0.25, -1), (2, 0.25, 14), 0.98, "3e312d", 0.54, 13)
    for i in range(32):
        a = i * tau / 32
        m.rod(
            (2 + 0.91 * cos(a), 0.25 + 0.91 * sin(a), 0),
            (2 + 0.71 * cos(a), 0.25 + 0.71 * sin(a), 8),
            0.035,
            rng.choice(["241f1c", "67452e", "342b23"]),
            0.009,
            n=4,
        )
    m.mesh("Fallen cedar", root)
    animal = group("Squirrel", root)
    m = Model()
    for p, s, c in [
        ((0, 0, 0.24), (0.144, 0.12, 0.23), "ba6a38"),
        ((0, -0.064, 0.21), (0.10, 0.081, 0.173), "e8c498"),
        ((0, -0.04, 0.45), (0.145, 0.128, 0.14), "cd7739"),
        ((0, -0.125, 0.415), (0.099, 0.064, 0.061), "f1d9ac"),
        ((0, -0.185, 0.434), (0.022, 0.025, 0.018), "261519"),
    ]:
        m.rock(p, s, c, rng, 0.015, 15, 10)
    for s in (-1, 1):
        for p, size, col in [
            ((s * 0.095, -0.125, 0.47), (0.028, 0.023, 0.035), "160f0c"),
            ((s * 0.102, -0.144, 0.48), (0.011, 0.009, 0.011), "ffffff"),
            ((s * 0.107, -0.021, 0.55), (0.043, 0.035, 0.075), "7c391e"),
            ((s * 0.105, -0.042, 0.064), (0.069, 0.12, 0.047), "8d471a"),
            ((s * 0.07, -0.144, 0.25), (0.032, 0.04, 0.065), "de9356"),
        ]:
            m.rock(p, size, col, rng, 0.015, 10, 7)
    for j in range(14):
        t = j / 14
        m.rock(
            (-0.27 * sin(t * pi * 0.94), 0.23, 0.14 + t * 0.58),
            (0.07 + 0.07 * sin(t * pi), 0.09, 0.11),
            "97431f" if j < 12 else "e9b984",
            rng,
            0.093,
            8,
            5,
        )
    m.mesh("Red squirrel", animal)
    return root, animal
