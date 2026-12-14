"""Grey uniform. All seams and folds follow the actual garment surfaces."""

from math import sin, cos, pi, tau, exp
from mathutils import Vector as V
from forms import Form, SIDES, spline, fuse


def fold(value, width):
    q = value / width
    return q * exp(-0.55 * q * q)


def welt(obj, pts, r=1.6):
    obj.tube(pts, r, None, 8, 1)


def button(p, center, axis, r):
    n = V(axis).normalized()
    up = V((0, 0, 1))
    u = up.cross(n).normalized()
    v = n.cross(u)

    def disc(t, h):
        return [
            center + n * h + r * t * (u * cos(tau * j / 32) + v * sin(tau * j / 32))
            for j in range(32)
        ]

    p.shell(
        [
            disc(t, h)
            for t, h in (
                (0.84, -3),
                (1, 0.1),
                (0.94, 3.3),
                (0.76, 4),
                (0.68, 2.6),
                (0.07, 3.3),
            )
        ],
        None,
        cap=True,
    )
    for i in range(3):
        a = i * tau / 3
        p.tube(
            [
                center + n * 3.3 + r * k * (v * cos(a) + u * sin(a))
                for k in (0.04, 0.27, 0.57)
            ],
            [1, 1.25, 0.65],
        )


def jacket():
    throat = Form("Throat")
    throat.loft(
        [
            (1442, 0, 12, 99, 66),
            (1498, 0, 8, 68, 60),
            (1558, 0, 3, 55, 52),
            (1605, 0, 5, 57, 54),
            (1628, 0, 8, 54, 43),
        ]
    )
    throat.done()
    p = Form("Jacket")
    heights = list(
        spline(
            [
                (909, 166, 115),
                (914, 174, 121),
                (933, 173, 118),
                (964, 166, 114),
                (990, 168, 117),
                (1016, 159, 109),
                (1045, 162, 112),
                (1077, 155, 108),
                (1112, 157, 106),
                (1150, 153, 104),
                (1215, 170, 110),
                (1270, 184, 122),
                (1338, 199, 131),
                (1390, 213, 126),
                (1428, 227, 110),
                (1456, 216, 94),
                (1473, 171, 82),
                (1491, 109, 69),
                (1505, 86, 62),
            ],
            7,
        )
    )

    def point(i, a, offset=0):
        z, w, d = heights[i]
        h = (z - 909) / 596
        q = sin(a)
        c = cos(a)
        slack = (
            2.3 * sin(6 * a + 4 * h)
            + 1.5 * cos(9 * a - 4 * h)
            + 2.2 * sin(2 * a - 15 * h)
        )
        for pos, slant, strength, span in (
            (975, -18, -8, 8),
            (1040, -38, 11, 12),
            (1080, 27, -10, 11),
            (1156, 71, -8, 13),
            (1306, 78, 8, 16),
        ):
            slack += (
                strength
                * fold(z - pos - slant * q + cos(4 * a + 5 * h) * 11, span)
                * (0.45 + 0.55 * abs(q))
            )
        # Set in a shallow overlapping placket instead of a painted line.
        seam = 0.035 + 0.86 * max(0, (z - 1194) / 304) ** 1.38
        delta = ((a - seam + pi) % tau) - pi
        slack += 4.4 * exp(-(((delta + 0.037) / 0.062) ** 2)) - 2.4 * exp(
            -(((delta - 0.047) / 0.022) ** 2)
        )
        return V(
            (
                q * (w + slack + offset),
                3 - c * (d + slack + offset),
                z + (7 * sin(3 * a + 0.8) - 11 * c) * (1 - h) ** 2,
            )
        )

    p.shell(
        [[point(i, tau * j / 128) for j in range(128)] for i in range(len(heights))],
        None,
        cap=True,
    )
    for i in (1, 5):
        welt(
            p, [point(i, tau * j / 128, 0.15) for j in range(129)], 1.6 if i == 1 else 1
        )
    seam = [0.035 + 0.86 * max(0, (r[0] - 1194) / 304) ** 1.38 for r in heights]
    welt(p, [point(i, seam[i], 1) for i in range(len(heights))], 2.2)
    for j in [54, 69, 82]:
        a = seam[j] - 0.112
        button(p, point(j, a, 2), (sin(a), -cos(a), 0), 10)
    for s, _ in SIDES:
        # Angled pocket that crosses the folds at the hips.
        for delta, r in ((0, 2.8), (0.08, 1.1)):
            welt(
                p,
                [point(i + 11, s * (0.57 + i * 0.014 + delta), 1.8) for i in range(34)],
                r,
            )
    welt(p, [point(i, pi, 1.0) for i in range(len(heights))], 1.2)
    p.done()


def collar():
    p = Form("Cowl")

    def loop(a, t, offset=0):
        x = sin(a)
        y = -cos(a)
        # Long bias folds turn down towards one side of the front.
        roll = sin(pi * t)
        phase = t + 0.14 * sin(2 * a - 0.61) + 0.12 * cos(3 * a + 2 * t)
        tuck = 13 * fold(phase - 0.50, 0.054) - 11 * fold(phase - 0.74, 0.065)
        r = (
            124
            + 40 * roll
            + 14 * t
            + roll * (tuck + 5 * cos(3 * a + 2 * t))
            + 5 * sin(5 * a + 2 * t)
            + offset
        )
        z = (
            1403
            + 145 * t
            + 26 * x
            + 14 * sin(2 * a + 1.41 * t)
            - 9 * cos(a)
            + 4 * sin(a * 4 - 3 * t)
        )
        return V((x * r, y * (r + 7) + 6, z))

    rings = [[loop(tau * j / 136, i / 64) for j in range(136)] for i in range(65)]
    # Round the upper hem into a hollow ring, so the collar also reads from above.
    for k in range(1, 18):
        t = k / 17
        rings.append(
            [
                V(
                    (
                        x * (1 - 0.64 * t),
                        y * (1 - 0.62 * t),
                        z + 12 * sin(pi * t) - 39 * t**2,
                    )
                )
                for x, y, z in rings[64]
            ]
        )
    # Close the lining through the inside, returning into the jacket at the hem.
    for k in range(1, 11):
        t = k / 11
        rings.append(
            [
                V(
                    (
                        x * (0.42 + 0.58 * t * t),
                        y * (0.42 + 0.58 * t * t),
                        z - 9 * sin(pi * t) + 29 * (1 - t) ** 3,
                    )
                )
                for x, y, z in rings[0]
            ]
        )
    p.shell(rings, None)
    n = len(rings[0])
    last = n * (len(rings) - 1)
    for i in range(n):
        j = (i + 1) % n
        p.f.append((last + i, last + j, j, i))
    for a, r in [(-0.37, 2.4), (-0.32, 1.18)]:
        welt(p, [loop(a + 0.115 * i / 64, i / 64, 1.0) for i in range(65)], r)
    for t in [0.36, 0.78]:
        angle = -0.16 + 0.115 * t
        across = loop(angle + 0.04, t) - loop(angle - 0.04, t)
        along = loop(angle, t + 0.05) - loop(angle, t - 0.05)
        axis = across.cross(along).normalized()
        button(p, loop(angle, t) + axis * 0.75, axis, 12)
    p.done()

    hood = Form("Hood")

    def drape(pt, a):
        x, y, z = pt
        h = (z - 1264) / 289
        ripple = (0.54 + 0.46 * sin(pi * h)) * (
            10 * sin(6 * a + 2 * h) + 3 * cos(13 * a - 4 * h)
        )
        drop = 23 * sin(a - 0.32) + 10 * sin(3 * a + h) + 12 * cos(a * 2) * h
        return (x * (1 + ripple * 0.0054), y - ripple * cos(a), z + drop)

    hood.loft(
        [
            (1280, 0, 124, 18, 8),
            (1293, 0, 126, 61, 20),
            (1325, 0, 127, 119, 39),
            (1361, 0, 120, 158, 59),
            (1407, 0, 110, 176, 82),
            (1459, 0, 105, 171, 83),
            (1491, 0, 92, 154, 66),
            (1528, 0, 79, 125, 46),
            (1540, 0, 57, 82, 23),
        ],
        drape,
        n=84,
        steps=6,
    )
    hood.done()


def sleeve(s, side):
    sleeve = Form("Sleeve." + side)
    rows = list(
        spline(
            [
                (1111, 306, 13, 52, 58),
                (1118, 306, 13, 63, 66),
                (1130, 302, 15, 68, 71),
                (1144, 297, 18, 65, 68),
                (1155, 295, 20, 71, 75),
                (1171, 289, 21, 77, 77),
                (1185, 284, 21, 71, 72),
                (1200, 280, 19, 68, 74),
                (1215, 276, 20, 79, 81),
                (1234, 269, 20, 75, 79),
                (1256, 262, 15, 68, 68),
                (1291, 248, 10, 72, 80),
                (1336, 230, 7, 71, 85),
                (1394, 210, 4, 79, 92),
                (1425, 201, 4, 75, 83),
                (1448, 194, 5, 62, 73),
                (1462, 184, 6, 45, 58),
                (1469, 177, 7, 24, 31),
                (1470, 165, 7, 10, 13),
            ],
            5,
        )
    )

    def point(i, a, offset=0):
        z, x, y, w, d = rows[i]
        t = (z - 1111) / 359
        f = 1.1 * sin(7 * a + t * 5) + 2.2 * sin(4 * a - 8 * t) + sin(11 * a + 3 * t)
        f += 8 * fold(z - 1300 - 51 * s * sin(a) + 16 * cos(3 * a), 12)
        f -= 6 * fold(z - 1341 + 67 * s * sin(a) + 14 * cos(2 * a), 14)
        drape = (
            (17 - 20 * t) * s * sin(a)
            + 3 * sin(3 * a + 9 * t)
            + 3 * cos(2 * a - 10 * t)
        ) * min(1, w / 45)
        return V(
            (
                s * x + (w + f + offset) * sin(a),
                y - (d + f + offset) * cos(a),
                z + drape,
            )
        )

    sleeve.shell(
        [[point(i, tau * j / 84) for j in range(84)] for i in range(len(rows))],
        None,
        cap=True,
    )
    for i in (4, 13):
        welt(sleeve, [point(i, tau * j / 84, 0.6) for j in range(85)], 1.45)
    sleeve.done()
    arm = Form("Arm." + side)

    def veins(pt, a):
        x, y, z = pt
        return V((x + 1.2 * sin(4 * a + z * 0.004), y + 0.9 * cos(3 * a), z))

    arm.loft(
        [
            (909, s * 369, -55, 13, 16),
            (928, s * 364, -49, 21, 26),
            (950, s * 360, -44, 26, 32),
            (991, s * 347, -29, 30, 37),
            (1057, s * 327, -7, 40, 44),
            (1111, s * 307, 12, 45, 49),
            (1140, s * 297, 18, 43, 45),
            (1174, s * 286, 22, 36, 39),
        ],
        veins,
    )
    arm.done()
    bands = Form("Bands." + side)
    for z0 in (938, 966):
        rows = []
        for dz in (-6, -4, 4, 6):
            z = z0 + dz
            f = (z - 929) / 60
            w, d = 25 + 7 * f, 31 + 7 * f
            r = 1.65 if abs(dz) == 4 else 0.45
            rows.append((z, s * (365 - 17 * f), -49 + 19 * f, w + r, d + r))
        bands.loft(
            rows,
            lambda v, a: (v.x, v.y, v.z + 8 * s * sin(a) - 8 * cos(a)),
            n=44,
            steps=2,
        )
    bands.done()


def trousers():
    p = Form("Trousers")
    p.loft(
        [
            (797, 0, 3, 49, 51),
            (828, 0, 6, 113, 91),
            (863, 0, 7, 151, 108),
            (897, 0, 5, 162, 109),
            (921, 0, 4, 163, 110),
            (947, 0, 4, 152, 99),
            (975, 0, 2, 142, 91),
        ]
    )
    for s, _ in SIDES:

        def pressed(pt, a):
            x, y, z = pt
            side = s * sin(a)
            h = (z - 149) / 818
            f = (
                1.34 * sin(5 * a + 4 * h)
                + 1.04 * cos(8 * a - 9 * h)
                + 1.34 * sin(3 * a + 20 * h)
            )
            for center, rise, w in [
                (218, -29, -11),
                (253, 16, 13),
                (290, -37, 7),
                (449, 20, 8),
                (495, -34, -14),
                (539, 19, 11),
                (712, -41, 7),
                (799, 43, -8),
                (851, -37, 7),
            ]:
                fold_z = (
                    z
                    - center
                    + rise * side
                    + 7 * sin(3 * a + 21 * h)
                    + 4 * s * cos(3 * a + 5 * h)
                )
                f += 0.78 * w * fold(fold_z, 11 if center < 600 else 15)
            return V(
                (x + sin(a) * f, y - cos(a) * f, z - 6 * side + 3 * cos(3 * a + 11 * h))
            )

        p.loft(
            [
                (z, s * x, y, w, d)
                for z, x, y, w, d in [
                    (145, 151, 8, 45, 52),
                    (166, 148, 8, 48, 57),
                    (187, 147, 7, 52, 63),
                    (203, 147, 7, 63, 68),
                    (219, 146, 9, 61, 65),
                    (234, 144, 9, 66, 68),
                    (266, 143, 11, 59, 67),
                    (334, 137, 10, 65, 74),
                    (397, 132, 4, 61, 71),
                    (448, 128, -6, 56, 63),
                    (487, 126, -14, 61, 68),
                    (510, 121, -15, 62, 71),
                    (541, 119, -14, 65, 75),
                    (615, 113, -10, 77, 90),
                    (678, 106, -10, 83, 98),
                    (753, 95, -5, 89, 105),
                    (814, 85, 0, 94, 106),
                    (863, 82, 6, 88, 104),
                    (926, 78, 7, 81, 95),
                    (962, 74, 6, 64, 70),
                ]
            ],
            pressed,
            n=80,
            steps=6,
        )
    fuse(p.done(), 2.95, 19)


def boot(s, side):
    p = Form("Boot." + side)

    def local(x, y, z):
        return V((s * 151 + 0.985 * x - s * 0.17 * y, y * 0.985 + s * x * 0.17, z))

    def shape(pt, a):
        x, y, z = pt
        return local(x * (1 + 0.083 * cos(a)), y, z)

    def piece(rows):
        p.loft([(z, 0, y, w, d) for z, y, w, d in rows], shape, n=64, steps=5)

    piece(
        [
            (0, -46, 53, 130),
            (4, -46, 59, 134),
            (18, -46, 61, 135),
            (23, -46, 62, 136),
            (29, -46, 62, 135),
            (33, -46, 58, 132),
        ]
    )
    piece(
        [
            (26, -46, 59, 133),
            (48, -46, 61, 131),
            (63, -40, 56, 125),
            (76, -22, 50, 104),
            (96, -6, 49, 84),
            (119, 3, 51, 72),
            (152, 7, 57, 72),
            (170, 8, 55, 68),
        ]
    )
    piece([(143, 7, 54, 70), (150, 7, 59, 71), (178, 7, 60, 72), (189, 7, 56, 69)])
    # Tongue, pairs of eyelets and crossing laces sit above the vamp.
    piece(
        [
            (62, -124, 32, 13),
            (83, -91, 35, 18),
            (112, -61, 32, 19),
            (157, -57, 34, 17),
            (177, -58, 33, 14),
            (190, -57, 27, 12),
        ]
    )
    for y, z, d in [
        (-127, 72, 16),
        (-104, 81, 12),
        (-85, 95, 10),
        (-76, 111, 8),
        (-74, 127, 9),
        (-72, 144, 10),
        (-71, 160, 10),
    ]:
        for sign in (-1, 1):
            x = 32 * sign
            p.oval(local(x, y + d + 2, z), (5, 4, 4), None, 16, 8)
            p.tube(
                [
                    local(x, y + d + 3, z),
                    local(0, y - 5, z + 3),
                    local(-x, y + d + 3, z + 7),
                ],
                [2.6, 2.95, 2.6],
                None,
                8,
                5,
            )
    for sign in (-1, 1):
        p.tube(
            [
                local(sign * x, y, z)
                for x, y, z in [
                    (53, -110, 46),
                    (55, -76, 57),
                    (49, -30, 70),
                    (50, 0, 94),
                    (51, 24, 119),
                    (49, 54, 145),
                ]
            ],
            [2, 4, 6, 6, 4, 2],
            None,
            10,
            4,
        )
    p.tube(
        [
            local(x, y, z)
            for x, y, z in [
                (-48, -127, 44),
                (-30, -161, 45),
                (0, -176, 48),
                (30, -161, 45),
                (48, -127, 44),
            ]
        ],
        2.0,
    )
    p.v = [(x, y, max(0, z)) for x, y, z in p.v]
    p.done()


def dress():
    jacket()
    collar()
    trousers()
    for s, side in SIDES:
        sleeve(s, side)
        boot(s, side)
