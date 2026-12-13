"""Close-up geometry for actors. Reuses control topology and costume landmarks."""

from math import exp, cos, sin, pi, sqrt
from mathutils import Vector as V
from random import Random
from actors import (
    Actor,
    INK,
    EYE,
    COAT,
    HOOD,
    FOLD,
    SCARF,
    DARK,
    GOLD,
    CLOAK,
    SPOT,
    CRATER,
)


def spline(values, steps):
    """Cubic interpolation through the knots, with one-sided tangents at the ends."""
    pts = [tuple(q) for q in values]
    for i in range(len(pts) - 1):
        for j in range(steps):
            f = j / steps
            yield tuple(
                b
                + 0.5
                * f
                * (
                    c
                    - a
                    + f * (2 * a - 5 * b + 4 * c - d + f * (3 * b - a - 3 * c + d))
                )
                for a, b, c, d in zip(
                    pts[max(0, i - 1)],
                    pts[i],
                    pts[i + 1],
                    pts[min(i + 2, len(pts) - 1)],
                )
            )
    yield pts[-1]


class Hero(Actor):
    def __init__(self, name):
        super().__init__(name)
        if not self.s:
            self.skin = "Ash.a3afb5"
            self.shade = "AshShadow.706b79"
        self.art = Random(753)

    def loft(self, k, c, rows, n=18, fold=0):
        if c in (CLOAK, HOOD, SCARF):
            return
        if k == "head" and n == 48:
            # Preserve the profile interpolation used for iris, tattoo and mouth placement.
            dense = []
            for a, b in zip(rows, rows[1:]):
                for i in range(6):
                    dense.append(tuple(x + (y - x) * i / 6 for x, y in zip(a, b)))
            return super().loft(k, c, dense + [rows[-1]], 80)
        if k == "head" and c == self.skin and rows[0][0] == 1627:
            rows = [
                (1627, 0, -106, 4, 5),
                (1630, 0, -108, 9, 9),
                (1634, 0, -110, 10, 13),
                (1637, 0, -111, 8, 15),
                (1642, 0, -108, 6, 13),
                (1652, 0, -104, 6, 11),
                (1667, 0, -102, 7, 7),
                (1677, 0, -98, 11, 6),
            ]
            return super().loft(k, c, list(spline(rows, 3)), 24)
        if fold and c != CRATER:
            rings = []
            for z, x, y, w, d in spline(rows, 4):
                if k.startswith(("lower", "upper")):
                    w *= 0.88
                    d *= 0.91
                if k.startswith(("shin", "thigh")):
                    w *= 0.95
                    d *= 0.95
                if k == "chest":
                    w *= 0.96
                    d *= 0.97
                ring = []
                for i in range(40):
                    a = 2 * pi * i / 40
                    ridge = sin(a * 5 + 0.011 * z) + 0.41 * sin(9 * a + 0.015 * z)
                    tension = sin(3 * a - z * 0.035 + 2 * sin(a))
                    f = 1 + fold * (0.66 * ridge + 0.46 * tension)
                    ring.append(
                        (
                            x + w * sin(a) * f,
                            y - d * cos(a) * f,
                            z + fold * 114 * sin(2 * a + z * 0.015),
                        )
                    )
                rings.append(ring)
            return self.surface(k, c, rings)
        if k.startswith(("hand", "lower", "foot")) and c != INK:
            rows = list(spline(rows, 4))
            n = 28
        super().loft(k, c, rows, n, fold)

    def stroke(self, k, c, pts, r=1, n=6):
        if c in (FOLD, "ClothShadow.b48d75"):
            return
        if (
            len(pts) >= 3
            and len(pts) < 10
            and not (
                c == INK
                and k == "head"
                and max(r if isinstance(r, list) else [r]) > 2.5
            )
        ):
            radii = r if isinstance(r, list) else [r] * len(pts)
            samples = list(spline([(*p, w) for p, w in zip(pts, radii)], 3))
            pts = [p[:3] for p in samples]
            r = [max(0.06, p[3]) for p in samples]
        super().stroke(k, c, pts, r, n)

    def arm(self, sign, side):
        super().arm(sign, side)
        hand = "hand" + side
        for i, name in enumerate(("index", "middle", "ring", "pinky", "thumb")):
            key = name + side
            for old in [slot for slot in self.meshes if slot[0] == key]:
                del self.meshes[old]
            x, y, z = self.pos[key]
            length = (84, 91, 84, 66, 65)[i]
            r = (11, 11.3, 10.3, 9.5, 13)[i]

            def axis(f):
                dx = (12 if i < 4 else 26) * f * f
                dy = ((i - 1.6) * 3 if i < 4 else -32) * f
                return V((x - sign * dx, y + dy, z - length * f))

            rows = []
            for f, d in spline(
                [
                    (-0.12, 0.38),
                    (-0.02, 1.02),
                    (0.12, 1.04),
                    (0.32, 0.92),
                    (0.45, 1),
                    (0.55, 0.91),
                    (0.66, 0.81),
                    (0.73, 0.86),
                    (0.83, 0.79),
                    (0.93, 0.75),
                    (1, 0.59),
                    (1.04, 0.19),
                ],
                2,
            ):
                u, v, w = axis(f)
                rows.append((w, u, v, d * r, d * r * 0.96))
            super().loft(key, self.skin, rows[::-1], 14)
            for f in (0.44, 0.48, 0.71):
                u, v, w = axis(f)
                size = r * (0.92 if f < 0.5 else 0.8)
                self.stroke(
                    key,
                    self.shade,
                    [
                        (u + sign * 0.82 * size, v - size * 0.55, w),
                        (u + sign * size, v, w + 1),
                        (u + sign * 0.82 * size, v + size * 0.55, w - 1),
                    ],
                    [0.08, 0.55, 0.08],
                )
            nail = INK if self.s else "Nail.747885"
            pts = []
            for f in (0.785, 0.83, 0.94, 1.005):
                u, v, w = axis(f)
                pts.append(
                    (
                        w,
                        u + sign * r * (0.73 if f < 0.98 else 0.58),
                        v,
                        1.9,
                        (0.3 if f in (0.785, 1.005) else 0.6) * r,
                    )
                )
            super().loft(key, nail, list(spline(pts[::-1], 3)), 14)
            if i < 4:
                self.oval(hand, self.skin, x + sign * 9, y, z + 8, 7.5, 10.8, 13)
                self.stroke(
                    hand,
                    self.skin,
                    [
                        (x + sign * 14, y, z + 7),
                        (x + sign * 22, y * 0.87, z + 33),
                        (x + sign * 25, y * 0.42, z + 82),
                    ],
                    [1.8, 3.1, 0.5],
                )
        x, y, z = self.pos[hand]
        self.oval(hand, self.skin, x - 14 * sign, -19, z - 49, 20, 26, 36, 20)
        for j in range(2):
            self.stroke(
                hand,
                self.shade,
                [
                    (x - sign * 18, -31, z - 75 + j * 15),
                    (x - sign * 27, -2, z - 72 + j * 16),
                    (x - sign * 25, 19, z - 67 + j * 14),
                    (x - sign * 15, 37, z - 77 + j * 14),
                ],
                [0.15, 0.64, 0.54, 0.1],
            )

    def body(self):
        super().body()
        k = "chest"
        if self.s:
            self.meshes.pop((k, GOLD))
            self.meshes.pop((k, DARK))
            for z, y in [(1190, -117), (1355, -135)]:
                self.oval(k, GOLD, 12, y, z, 8, 4, 8)
            self.stroke(
                k,
                DARK,
                [
                    (0, -122, 940),
                    (3, -116, 1035),
                    (0, -99, 1090),
                    (3, -112, 1190),
                    (1, -132, 1338),
                    (0, -118, 1414),
                ],
                1.6,
            )

            # Gather a biased red cowl around the throat. Contours sit on the same cloth.
            def collar(a, f):
                rise = sin(pi * f)
                pleat = sin(14 * f + 1.4 * sin(a) + 0.55 * sin(3 * a))
                r = 96 + 54 * rise + 27 * f + rise * 7 * pleat
                return V(
                    (
                        (r + 6) * sin(a),
                        -17 - (r - 15) * cos(a),
                        1412
                        + 124 * f
                        + 20 * sin(a + 0.27)
                        - 16 * cos(a)
                        + 9 * sin(3 * a + f),
                    )
                )

            rings = [
                [collar(i * pi / 48, j / 32) for i in range(96)] for j in range(33)
            ]
            self.surface(k, HOOD, rings)
            for j in (0.23, 0.62, 0.91):
                pts = [
                    collar(-1.42 + i * 0.064, j + 0.055 * sin(i * 0.17))
                    for i in range(46)
                ]
                super().stroke(
                    k, FOLD, pts, [0.2 + 2 * sin(pi * i / 45) for i in range(46)]
                )
            for f in (0.39, 0.74):
                x, y, z = collar(-0.19, f)
                self.oval(k, FOLD, x, y, z, 13, 4, 13)
                self.oval(k, GOLD, x, y - 4, z, 9, 4, 9)
                self.oval(k, "BrassLight.efbf66", x - 2, y - 7, z + 2, 4, 1, 3)
            edge = [collar(-0.34 + 0.11 * j / 32, j / 32) for j in range(33)]
            super().stroke(k, FOLD, edge, 2.7)
            return
        self.meshes.pop((k, SPOT))

        def cloth(a, t):
            r = sin(pi * t / 2) ** 5
            wav = (
                sin(8 * a + 1.2 * t)
                + 0.49 * cos(14 * a - 1.9 * t)
                + 0.45 * sin(3 * a + t)
            )
            f = 1 + (0.062 - 0.039 * t) * wav
            return V(
                (
                    (330 - 13 * t - 102 * r) * f * sin(a),
                    -(191 - 38 * r) * f * cos(a),
                    689
                    + 423 * t
                    + (1 - t) * (21 * sin(3 * a + 0.7) + 14 * cos(6 * a))
                    + 8 * sin(2 * a),
                )
            )

        self.surface(
            k,
            "Ochre.d2a440",
            [[cloth(i * pi / 80, j / 30) for i in range(160)] for j in range(31)],
        )
        for i in range(6):
            for j in range(14 - i):
                a = (j + self.art.uniform(-0.34, 0.34) + i * 0.54) * pi * 2 / (14 - i)
                t = 0.09 + 0.139 * i + self.art.uniform(-0.03, 0.03)
                r = self.art.uniform(10, 32)
                vs, fs = self.meshes[k, "Spots.402a28"]
                start = len(vs)
                for d in (0, 0.52, 1):
                    for b in range(18):
                        th = b * pi / 9
                        rr = r * d * (1 + 0.24 * sin(3 * th + a) + 0.09 * cos(6 * th))
                        aa = a + cos(th) * rr / 248
                        v = cloth(aa, t + sin(th) * rr / 446)
                        vs.append(v + V((sin(aa), -cos(aa), 0.2)) * 2.1)
                for b in range(18):
                    n = (b + 1) % 18
                    fs.append((start, start + 18 + b, start + 18 + n))
                    fs.append(
                        (start + 18 + b, start + 36 + b, start + 36 + n, start + 18 + n)
                    )
        for j in range(3):
            rings = []
            for m in range(17):
                ph = 3.1 * (m / 16 - 0.5)
                ring = []
                for i in range(72):
                    a = pi * i / 36
                    w = cos(ph) * (39 + 6 * cos(5 * a + j))
                    ring.append(
                        (
                            (191 - j * 9 + w) * sin(a),
                            -17 - (157 + w) * cos(a),
                            1010
                            + 36 * j
                            + 45 * sin(ph)
                            + 12 * sin(2 * a + j)
                            + 14 * sin(a - 0.6),
                        )
                    )
                rings.append(ring)
            self.surface(k, SCARF, rings)
            super().stroke(
                k,
                "ScarfShadow.b89e83",
                rings[6][:23],
                [0.2 + 1.9 * sin(pi * i / 22) for i in range(23)],
            )


def build(name):
    actor = Hero(name)
    actor.body()
    actor.face()
    root, j = actor.finish()
    for o in root.children_recursive:
        if o.type == "MESH":
            o.data.polygons.foreach_set("use_smooth", [True] * len(o.data.polygons))
    return root, j
