"""Cut and drape of the stand-alone character. All parts share the same rest coordinates."""

from math import exp
from atelier import Piece, V, RAMP, SKIN, INK, GOLD, SHADE, sin, cos, pi, tau, spline

NAVY = "303450"
RED = "c1273e"
BOOT = "b6323c"
SEAM = "131222"
LAPEL = "424868"
SILK = "801e35"
RAMP.update(
    {
        NAVY: ("0b0c1b", "181c34", NAVY, "444c70"),
        LAPEL: ("0f1123", "232846", LAPEL, "656f90"),
        RED: ("3e1026", "821631", RED, "f24146"),
        SILK: ("310f26", "59142a", SILK, "a62a42"),
        BOOT: ("3d1022", "731933", BOOT, "e35145"),
        "373146": ("0c0b1a", "1c1b2e", "373146", "54495a"),
    }
)


def ring(pt, n=64):
    return [pt(tau * i / n) for i in range(n)]


def tube(p, rows, color, field=None, n=56, k=4):
    def vertex(a, z, x, y, w, d):
        if field:
            return field(a, z, x, y, w, d)
        return (x + w * sin(a), y - d * cos(a), z)

    p.shell(
        [ring(lambda a: vertex(a, *row), n) for row in spline(rows, k)], color, cap=True
    )


def crest(obj, x, y, z, r, sign=-1):
    obj.oval((x, y, z), (r, 4, r), "622c31")
    obj.oval((x, y + 3 * sign, z), (r * 0.88, 3, r * 0.88), GOLD)
    for deg in [0, pi * 2 / 3, -pi * 2 / 3]:
        obj.tube(
            [
                (x + r * 0.47 * sin(deg), y + 5.7 * sign, z + r * 0.47 * cos(deg)),
                (x, y + 6 * sign, z),
                (
                    x + r * 0.32 * sin(deg + 0.83),
                    y + 5.9 * sign,
                    z + r * 0.32 * cos(deg + 0.83),
                ),
            ],
            [0.6, 1.25, 0.48],
            "733627",
            5,
        )
    obj.oval(
        (x - r * 0.31, y + 5 * sign, z + r * 0.35), (1.9, 1.2, 1.6), "ffe3a0", 12, 6
    )


def jacket():
    p = Piece("Tunic")

    def cloth(a, z, x, y, w, d):
        # Long tension lines from the right shoulder and shorter compression wrinkles at the waist.
        t = (z - 935) / 550
        q = sin(a)
        g = 0.48 + 0.52 * cos(a)
        curve = sin(a * 5 + t * 5) * 0.016 + sin(a * 8 - t * 3) * 0.009
        for h, b, sign, size in [
            (967, 42, 1, 8),
            (1022, -23, -1, 9),
            (1065, 48, 1, 7),
            (1132, -58, -1, 10),
            (1320, 55, -1, 6),
            (1350, 23, 1, 3.5),
        ]:
            v = (z - h - b * q + 12 * sin(4 * a + t * 3)) / size
            curve += sign * 0.035 * v * exp(-0.25 * v * v) * (0.7 + 0.4 * g)
        return V(
            (
                x + w * q * (1 + curve),
                y - d * cos(a) * (1 + curve),
                z + (1 - t) ** 2 * (7 * sin(2 * a + 0.4) - 10 * cos(a)),
            )
        )

    rows = [
        (910, 0, 2, 162, 106),
        (917, 0, 2, 166, 109),
        (936, 0, 2, 159, 108),
        (972, 0, 2, 160, 107),
        (997, 0, 3, 154, 102),
        (1016, -2, 4, 158, 105),
        (1051, 0, 6, 146, 97),
        (1075, 2, 5, 152, 99),
        (1113, 2, 6, 142, 92),
        (1175, 0, 3, 151, 91),
        (1238, 0, 0, 163, 102),
        (1289, 0, -3, 172, 115),
        (1350, 0, -4, 190, 120),
        (1390, 0, 0, 207, 111),
        (1424, 0, 4, 213, 99),
        (1448, 0, 9, 202, 90),
        (1475, 0, 7, 140, 78),
        (1505, 0, 7, 79, 62),
    ]
    data = list(spline(rows, 5))
    p.shell([ring(lambda a: cloth(a, *r), 88) for r in data], NAVY, cap=True)

    def on(a, i, depth=1.9):
        return cloth(a, *data[i]) + V((sin(a), -cos(a), 0)) * depth

    for offset, r, c in [(0, 2.15, SEAM), (0.022, 0.87, LAPEL)]:
        pp = [
            on(-0.035 + offset + 0.66 * max(0, (row[0] - 1210) / 280) ** 1.25, i)
            for i, row in enumerate(data)
        ]
        p.tube(pp, r, c, 6, 1)
    for i in [1, 4]:
        p.tube(
            [on(a * tau / 90, i) for a in range(91)],
            1.22,
            SEAM if i == 1 else LAPEL,
            5,
            1,
        )
    for a in (-1.93, 1.93, pi):
        p.tube(
            [on(a + 0.1 * sin(i / 30), i) for i in range(len(data))], 1.03, SEAM, 6, 1
        )
    for s in (-1, 1):
        p.tube(
            [on(s * (0.54 + 0.47 * t / 21), 14 + t) for t in range(22)],
            3.65,
            SEAM,
            7,
            1,
        )
        p.tube(
            [on(s * (0.60 + 0.47 * t / 21), 14 + t) for t in range(22)],
            1.5,
            LAPEL,
            6,
            1,
        )
    for i in (37, 57, 68):
        t = (data[i][0] - 1210) / 280
        pt = on(0.065 + 0.66 * max(0, t) ** 1.25, i)
        crest(p, *pt, 10)
    # Breast welt, diagonally cut over the shoulder.
    a = [on(0.52 + 0.57 * t / 22, 60 + int(2 * t / 22), 2.6) for t in range(23)]
    p.tube(a, 1.84, SEAM, 6, 1)
    p.done()
    hood = Piece("Hood")

    def drape(a, z, x, y, w, d):
        u = (z - 1289) / 246
        f = 1 + 0.061 * sin(4 * a + u * 5) + 0.037 * sin(9 * a - u * 7)
        return V(
            (
                w * sin(a) * f,
                y - d * cos(a) * f,
                z + 15 * sin(2 * a + u * 2) + 17 * sin(a),
            )
        )

    tube(
        hood,
        [
            (1299, 0, 110, 42, 16),
            (1320, 0, 114, 91, 32),
            (1351, 0, 107, 153, 51),
            (1384, 0, 106, 166, 66),
            (1420, 0, 101, 179, 74),
            (1452, 0, 99, 164, 72),
            (1483, 0, 96, 153, 57),
            (1516, 0, 77, 139, 36),
            (1536, 0, 52, 94, 12),
        ],
        RED,
        drape,
        n=80,
        k=6,
    )
    hood.done()
    collar = Piece("Cowl")

    def hoodpt(a, t):
        # Crossing lapel and a gathered roll at the back.
        f = sin(pi * t)
        crease = sin(t * 14 + 2.65 * sin(2 * a + 0.7) + 1.8 * cos(a))
        r = 120 + 37 * f + 10 * t + 8 * crease * f + 4 * sin(5 * a + 0.3)
        y = 4 - (r + 8 * cos(a)) * cos(a)
        z = (
            1401
            + 139 * t
            + sin(a + 0.15) * 27
            + 12 * sin(a * 2 - 2 * t)
            - 10 * cos(a)
            + 6 * cos(3 * a + t * 4)
        )
        return V((r * sin(a), y, z))

    rings = [ring(lambda a: hoodpt(a, i / 48), 104) for i in range(49)]
    for i in range(1, 13):
        u = i / 12
        rings.append(
            [
                V(
                    (
                        x * (1 - 0.55 * u),
                        y * (1 - 0.54 * u),
                        z + 7 * sin(pi * u) - 26 * u,
                    )
                )
                for x, y, z in rings[48]
            ]
        )
    collar.shell(rings, lambda i, j: SILK if j > 53 else RED)

    def trace(coords, r, c):
        pts = []
        for a, t in coords:
            pts.append(hoodpt(a, t) + V((sin(a), -cos(a), 0)) * 1.45)
        collar.tube(pts, r, c, 7, 1)

    trace([(-0.37 + 0.18 * i / 40, i / 40) for i in range(41)], 2.2, "5e1027")
    for i in (12, 31):
        x, y, z = hoodpt(-0.25 + 0.18 * i / 40, i / 40)
        crest(collar, x, y - 2, z, 11.8)
    for s in (-1, 1):
        for t0 in [0.28, 0.72]:
            trace(
                [
                    (s * (0.18 + i / 23), t0 + 0.103 * sin(i / 8 + 2 * s))
                    for i in range(37)
                ],
                [0.1 + 1.4 * sin(pi * i / 36) for i in range(37)],
                SILK,
            )
    collar.done()


def twist(v, s):
    # Neutral forearm pronation, shared by the mesh and the finger rest bones.
    x, y, z = v
    a = -s * 0.80 * min(1, max(0, (1020 - z) / 108))
    xx = (307 + 0.176 * (932 - z)) * s
    yy = -46 - (932 - z) * 0.326
    return V(
        (
            xx + (x - xx) * cos(a) - (y - yy) * sin(a),
            yy + (x - xx) * sin(a) + (y - yy) * cos(a),
            z,
        )
    )


def arm(s, side):
    def finish(part):
        part.v = [twist(v, s) for v in part.v]
        part.done()

    p = Piece("Sleeve." + side)

    def field(a, z, x, y, w, d):
        t = (z - 1134) / 304
        f = (
            1
            + 0.03 * sin(a * 6 + t * 6)
            + 0.018 * sin(a * 11 - t * 9)
            + 0.032 * sin(2 * a + t * 19)
        )
        return (
            s * x + w * sin(a) * f,
            y - d * cos(a) * f,
            z
            + sin(a) * s * (9 - 24 * max(t, 0) ** 4) * min(1.0, w / 55.0)
            + sin(a * 3 + t * 6) * max(0.2, 4 * (1 - t)),
        )

    sleeve = [
        (1118, 267, 21, 54, 59),
        (1128, 266, 20, 64, 65),
        (1145, 263, 20, 60, 60),
        (1155, 263, 20, 73, 74),
        (1170, 261, 19, 77, 75),
        (1189, 256, 20, 64, 65),
        (1202, 251, 22, 67, 72),
        (1216, 253, 20, 75, 78),
        (1248, 244, 17, 65, 67),
        (1265, 241, 16, 69, 68),
        (1313, 232, 9, 67, 73),
        (1395, 209, 8, 68, 83),
        (1425, 198, 6, 64, 78),
        (1443, 183, 7, 51, 60),
        (1451, 165, 8, 34, 44),
        (1456, 154, 7, 14, 20),
    ]
    tube(p, sleeve, NAVY, field, n=56, k=5)
    tube(
        p,
        [
            (1121, 265, 19, 58, 61),
            (1128, 266, 20, 65, 67),
            (1139, 265, 20, 64, 67),
            (1143, 265, 21, 62, 65),
        ],
        LAPEL,
        field,
    )
    for j in (2, 6):
        p.tube([field(k * tau / 55, *sleeve[j]) for k in range(56)], 1.2, SEAM, 6, 1)
    p.done()
    arm = Piece("Forearm." + side)

    def contour(a, z, x, y, w, d):
        f = 1 + 0.041 * sin(3 * a + s * z * 0.01) + 0.018 * sin(6 * a + 0.011 * z)
        return V(
            (
                s * x + w * sin(a) * f,
                y - d * cos(a) * f,
                z + 8 * sin(a) * s - 5 * cos(a),
            )
        )

    lower = [
        (907, 311, -53, 24, 30),
        (932, 307, -46, 25, 32),
        (970, 300, -33, 30, 34),
        (1010, 292, -19, 35, 39),
        (1066, 282, 2, 43, 46),
        (1103, 275, 12, 44, 49),
        (1142, 265, 21, 43, 46),
        (1184, 256, 22, 35, 38),
        (1205, 252, 20, 24, 26),
    ]
    tube(arm, lower, SKIN, contour, 48, 6)
    for x, y, z, w, d in [(302, -37, 955, 29.8, 35), (297, -28, 982, 34, 38)]:
        tube(
            arm,
            [(z, x, y, w, d), (z + 12, x - 2.6, y + 4, w + 1.6, d + 1.4)],
            INK,
            contour,
            52,
            2,
        )
    finish(arm)
    palm = Piece("Palm." + side)
    tube(
        palm,
        [
            (831, 325, -81, 14, 34),
            (841, 324, -78, 20, 43),
            (870, 322, -68, 24, 46),
            (895, 317, -61, 24, 37),
            (922, 308, -49, 24, 32),
            (935, 306, -45, 21, 26),
        ],
        SKIN,
        contour,
    )
    palm.oval((s * 310, -94, 873), (19, 25, 32), SKIN)
    for j, name in enumerate(["Index", "Middle", "Ring", "Little", "Thumb"]):
        finger = Piece(name + "." + side)
        x = 324
        y = -111 + j * 22
        z = 846 - 2 * j
        length = (83, 88, 80, 66, 65)[j]
        r = [10, 10.6, 9.8, 8.8, 11.8][j]
        if j == 4:
            x, y, z = 310, -99, 888

        def path(t):
            if j == 4:
                return V((s * (x - 26 * t), y - 43 * t + 4 * t * t, z - length * t))
            return V(
                (
                    s * (x + 10 * t - (24 + j * 3) * t * t),
                    y + (j - 1.6) * 7 * t - 17 * t,
                    z - length * t,
                )
            )

        if j < 4:
            palm.tube(
                [
                    (s * 333, y, z + 3),
                    (s * 343, y + 7, z + 25),
                    (s * 333, -53 + (j - 1.5) * 12, 909),
                ],
                [2.5, 2, 1],
                SKIN,
            )
        fp = [path(t) for t in (0, 0.12, 0.31, 0.48, 0.59, 0.74, 0.82, 0.96, 1, 1.02)]
        finger.tube(
            fp,
            [r * q for q in (0.93, 1, 0.86, 0.98, 0.9, 0.84, 0.88, 0.82, 0.59, 0.17)],
            SKIN,
            14,
            2,
        )
        tip = path(0.885) + V((s * r * 0.72, 0, -1))
        finger.oval(tip, (2.85, r * 0.70, 8.4), INK, 20, 12)
        for f in (0.46, 0.71):
            a = path(f) + V((s * r * 0.96, 0, 0))
            finger.tube(
                [a + V((-s * 2, -6, 1)), a, a + V((-s * 2, 6, 0.6))],
                [0.1, 0.7, 0.1],
                SHADE,
            )
        finish(finger)
    finish(palm)


def build():
    jacket()
    arm(1, "L")
    arm(-1, "R")
    for s, side in ((1, "L"), (-1, "R")):
        trousers(s, side)
        shoe(s, side)


def trousers(s, side):
    leg = Piece("Leg." + side)
    if s == 1:
        waist = Piece("Seat")
        tube(
            waist,
            [
                (810, 0, 6, 23, 35),
                (827, 0, 7, 61, 67),
                (868, 0, 2, 142, 100),
                (906, 0, 3, 163, 109),
                (950, 0, 3, 147, 99),
                (988, 0, 0, 141, 82),
            ],
            NAVY,
        )
        waist.done()

    def field(a, z, x, y, w, d):
        phase = a * 5 + 0.007 * z * s
        amp = (
            0.026
            + 0.032 * exp(-(((z - 490) / 81) ** 2))
            + 0.041 * exp(-(((z - 211) / 60) ** 2))
        )
        f = 1 + amp * (
            0.86 * sin(phase)
            + 0.63 * sin(3 * a + 0.032 * z)
            + 0.26 * cos(7 * a - 0.009 * z)
        )
        q = sin(a) * s
        for h, slant, amount in [
            (239, -11, 6),
            (485, -22, 8),
            (551, 39, -6),
            (811, -40, 7),
            (865, 32, 8),
            (747, -25, -4),
        ]:
            weight = (z - h - slant * q + 7 * sin(a * 3)) / 11
            f += 0.02 * weight * amount * exp(-weight * weight * 0.44)
        return V(
            (
                x * s + w * sin(a) * f,
                y - d * cos(a) * f,
                z - 10 * q + 4 * sin(4 * a - 0.01 * z),
            )
        )

    rows = [
        (142, 156, 7, 49, 56),
        (182, 155, 8, 57, 59),
        (198, 154, 7, 68, 61),
        (216, 153, 8, 56, 57),
        (249, 150, 6, 63, 59),
        (291, 147, 7, 57, 58),
        (373, 139, 9, 62, 67),
        (441, 133, -6, 56, 63),
        (474, 132, -17, 60, 66),
        (503, 129, -13, 69, 73),
        (516, 128, -9, 62, 64),
        (533, 124, -8, 70, 75),
        (603, 116, -12, 74, 86),
        (675, 111, -6, 83, 91),
        (767, 93, 3, 92, 102),
        (815, 87, 6, 92, 103),
        (872, 82, 5, 91, 100),
        (914, 79, 5, 82, 99),
        (968, 77, 4, 72, 85),
    ]
    heights = list(spline(rows, 6))
    leg.shell([ring(lambda a: field(a, *r), 64) for r in heights], NAVY, cap=True)
    for t in (pi * 0.54, pi * 0.59):
        leg.tube(
            [field(s * t, *r) + V((s * 1.35, 0, 0)) for r in heights],
            1.42 if t < 1.8 else 0.74,
            SEAM if t < 1.8 else LAPEL,
            6,
            1,
        )
    leg.done()


def shoe(s, side):
    foot = Piece("High top." + side)

    def local(x, y, z):
        return V((s * (157 + x * 0.98 - y * 0.19), x * 0.19 + y * 0.98, z))

    def shoept(a, z, x, y, w, d):
        f = 1 + 0.065 * cos(a)
        return local(w * sin(a) * f + x, y - d * cos(a), z)

    def panel(rows, c):
        tube(foot, rows, c, shoept, 56, 4)

    panel(
        [
            (0, 0, -48, 57, 130),
            (7, 0, -48, 62, 134),
            (23, 0, -48, 62, 134),
            (28, 0, -48, 60, 129),
        ],
        SEAM,
    )
    panel(
        [
            (16, 0, -50, 62, 134),
            (18, 0, -50, 63, 135),
            (23, 0, -50, 63, 135),
            (30, 0, -50, 62, 133),
        ],
        "574351",
    )
    panel(
        [
            (26, 0, -50, 60, 132),
            (46, 0, -51, 61, 132),
            (63, 0, -43, 58, 123),
            (77, 0, -25, 53, 104),
            (93, 0, -10, 47, 83),
            (119, 0, 2, 51, 71),
            (157, 0, 7, 55, 70),
            (172, 0, 8, 56, 67),
        ],
        BOOT,
    )
    panel(
        [
            (135, 0, 6, 54, 69),
            (154, 0, 7, 59, 72),
            (170, 0, 8, 58, 72),
            (185, 0, 8, 60, 70),
        ],
        "801e35",
    )
    for y, z, width, d in [
        (-141, 63, 31, 13),
        (-118, 76, 34, 8),
        (-90, 93, 31, 7),
        (-71, 111, 28, 6),
        (-65, 131, 29, 7),
        (-64, 148, 33, 6),
    ]:
        for mirror in (1, -1):
            foot.tube(
                [
                    local(mirror * width, y + d + 6, z - 4),
                    local(0, y - 4, z + 3),
                    local(-mirror * width, y + d + 6, z + 8),
                ],
                [2.3, 2.4, 1.86],
                SEAM,
                7,
            )
            foot.oval(
                local(mirror * width, y + d + 5, z + 2), (3.5, 3, 3.2), "da8f58", 10, 8
            )
    foot.tube(
        [
            local(x, y, z)
            for x, y, z in [
                (-51, -80, 43),
                (-44, -140, 49),
                (-23, -171, 48),
                (0, -182, 45),
                (23, -171, 48),
                (44, -140, 49),
                (51, -80, 43),
            ]
        ],
        1.8,
        SILK,
    )
    for sign in (1, -1):
        foot.tube(
            [
                local(sign * x, y, z)
                for x, y, z in [
                    (60, -65, 47),
                    (50, -31, 55),
                    (51, -7, 93),
                    (51, 12, 115),
                    (47, 48, 132),
                ]
            ],
            [2, 4, 4.3, 5, 2.5],
            SEAM,
        )
        foot.tube(
            [
                local(sign * x, y, z)
                for x, y, z in [
                    (58, -63, 51),
                    (52, -30, 58),
                    (54, -6, 96),
                    (53, 12, 118),
                ]
            ],
            1.8,
            "ec684d",
        )
    foot.done()
