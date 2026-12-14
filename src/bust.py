"""Clay portrait. Relief, eyelid margins and locks have actual thickness."""

from math import sin, cos, exp, pi, tau, sqrt
from random import Random
from bisect import bisect_right
from mathutils import Vector as V
from forms import Form, spline, SIDES

# Sagittal profile. Height, half breadth, front, back.
HEAD = list(
    spline(
        [
            (1557, 8, -85, -66),
            (1562, 22, -94, -47),
            (1574, 42, -100, -20),
            (1592, 60, -100, 14),
            (1609, 73, -103, 46),
            (1623, 80, -102, 72),
            (1648, 87, -103, 97),
            (1668, 89, -101, 107),
            (1690, 90, -102, 112),
            (1717, 88, -99, 112),
            (1741, 83, -90, 105),
            (1765, 69, -70, 89),
            (1785, 43, -37, 62),
            (1796, 11, -1, 25),
            (1797, 2, 9, 14),
        ],
        6,
    )
)
HEIGHTS = [r[0] for r in HEAD]


def profile(z):
    i = max(0, min(len(HEAD) - 2, bisect_right(HEIGHTS, z) - 1))
    t = (z - HEIGHTS[i]) / (HEIGHTS[i + 1] - HEIGHTS[i])
    return tuple(a + (b - a) * t for a, b in zip(HEAD[i][1:], HEAD[i + 1][1:]))


def relief(x, z):
    x = abs(x)

    def mound(cx, cz, w, h):
        return exp(-(((x - cx) / w) ** 2) - ((z - cz) / h) ** 2)

    return (
        7.1 * mound(38, 1665, 23, 13)
        - 5.7 * mound(36, 1678 + 0.19 * x, 28, 7)
        - 4.3 * mound(51, 1643, 21, 12)
        + 2.0 * mound(63, 1616, 15, 14)
        - 11.6 * mound(0, 1651, 8.5, 26)
        - 12.1 * mound(0, 1635, 9.4, 8.7)
        - 6.3 * mound(8, 1632, 5.8, 5.7)
        + 3.5 * mound(7, 1629.7, 2.6, 1.9)
        - 3.8 * mound(0, 1607, 29, 11)
        + 2.3 * mound(0, 1591, 20, 6)
        - 2.3 * mound(0, 1575, 15, 9)
    )


def front(x, z, offset=0):
    w, a, b = profile(z)
    f = min(0.99999, abs(x) / w)
    return V(
        (
            x,
            0.5 * (a + b)
            - 0.5 * (b - a) * sqrt(1 - f**2.52)
            + relief(x, z) * (1 - f**5)
            - offset,
            z,
        )
    )


def surface(theta, z):
    w, a, b = profile(z)
    x = w * sin(theta)
    if cos(theta) >= 0:
        return front(x, z)
    return V((x, 0.5 * (a + b) - 0.5 * (b - a) * cos(theta), z))


def face():
    base = Form("Skull")
    base.shell(
        [
            [surface(i * tau / 164, 1557 + 240 * j / 156) for i in range(164)]
            for j in range(157)
        ],
        None,
        cap=True,
    )
    base.done()
    ears = Form("Ears")
    for s, _ in SIDES:

        def ear(u, v, h):
            return V(
                (
                    s * (89 + 0.80 * u + 0.24 * v + 0.60 * h),
                    -3 + 0.60 * u - 0.8 * h,
                    1640 + v,
                )
            )

        rings = []
        for r, h in [
            (0, 0),
            (0.18, -1),
            (0.47, 1),
            (0.63, 3),
            (0.77, 7),
            (0.89, 8),
            (1, 4),
            (0.94, -3),
            (0.68, -7),
            (0.15, -10),
        ]:
            row = []
            for j in range(46):
                a = j * tau / 46
                u = 15.5 * max(0.03, r) * cos(a) * (1 + 0.21 * sin(a)) - 4
                v = 32 * r * sin(a)
                row.append(ear(u, v, h))
            rings.append(row)
        ears.shell(rings if s < 0 else rings[::-1], None, cap=True)
        for line, r in [
            (
                [
                    (-9, 19, 4),
                    (0, 15, 6),
                    (3, 10, 6),
                    (-5, 0, 4),
                    (-2, -8, 4),
                    (-7, -16, 4),
                ],
                [1, 2.6, 2.8, 2, 2, 1],
            ),
            ([(-12, 2, 5), (-10, -4, 7), (-9, -8, 3)], [2, 3, 1]),
        ]:
            ears.tube([ear(*v) for v in line], r)
    ears.done()


def applique(p, s, knots, depth=1.6):
    # A planar taper that wraps over the cheek. Each point is (x,z,half-width).
    path = list(spline(knots, 8))
    rings = []
    for i, (x, z, w) in enumerate(path):
        u, v, _ = path[max(i - 1, 0)]
        a, b, _ = path[min(len(path) - 1, i + 1)]
        n = max(0.01, ((b - v) ** 2 + (a - u) ** 2) ** 0.5)
        dx, dz = -(b - v) / n, (a - u) / n
        ring = []
        for j in range(16):
            angle = j * tau / 16
            h = w * cos(angle)
            d = min(1, w * 2) * depth * (0.18 + 0.82 * sin(angle))
            ring.append(front((x + h * dx) * s, z + h * dz, d))
        rings.append(ring if s > 0 else ring[::-1])
    p.shell(rings, None, cap=True)


def contours():
    brow = Form("Brows")
    lips = Form("Mouth")
    marks = Form("Emblems")
    for s, _ in SIDES:
        applique(
            brow,
            s,
            [
                (8, 1672, 0.25),
                (20, 1677, 4.4),
                (43, 1687, 3.9),
                (59, 1690, 2.05),
                (74, 1685, 0.08),
            ],
            3.9,
        )
        applique(
            marks,
            s,
            [(6, 1688, 0.1), (10, 1700, 2.3), (17, 1707, 4.6), (12, 1721, 0.08)],
        )
        applique(
            marks,
            s,
            [
                (28, 1637, 0.12),
                (44, 1634, 2.2),
                (61, 1635, 3.7),
                (74, 1641, 3.1),
                (81, 1647, 0.25),
            ],
        )
        applique(
            marks,
            s,
            [
                (77, 1640, 0.15),
                (73, 1624, 2.7),
                (60, 1599, 2.3),
                (33, 1586, 1.8),
                (23, 1573, 0.13),
            ],
        )
        applique(marks, s, [(18, 1585, 0.24), (14, 1580, 3.1), (9, 1566, 0.18)])
    applique(
        marks,
        1,
        [
            (-31, 1646, 0.1),
            (-15, 1648, 1.2),
            (0, 1654, 2.55),
            (15, 1648, 1.2),
            (31, 1646, 0.1),
        ],
        1.35,
    )
    applique(marks, 1, [(0, 1704, 0.1), (0, 1713, 2.35), (0, 1720, 0.1)])
    for s, _ in SIDES:
        applique(lips, s, [(4, 1629, 0.05), (7, 1630, 0.8), (11, 1629, 0.04)], 1.4)
    # A half smile. Upper and lower volumes turn into the cheek at different heights.
    applique(
        lips,
        1,
        [
            (-33, 1605, 0.08),
            (-19, 1607, 1.8),
            (-5, 1608, 2),
            (0, 1607.7, 1.4),
            (7, 1608.4, 2.2),
            (27, 1609, 1.35),
            (43, 1615, 0.08),
        ],
        1.92,
    )
    applique(
        lips,
        1,
        [
            (-33, 1605, 0.11),
            (-21, 1602, 1.15),
            (0, 1600.8, 2.8),
            (15, 1601, 2.3),
            (31, 1607, 1.86),
            (43, 1615, 0.08),
        ],
        2.45,
    )
    applique(lips, 1, [(36, 1619, 0.05), (43, 1615, 1.05), (42, 1608, 0.07)], 1.5)
    for obj in (marks, brow, lips):
        obj.done()


def gaze():
    eyes = Form("Eyes")
    lids = Form("Lids")
    for s, _ in SIDES:
        for secondary in (False, True):
            start, end = (31, 71) if secondary else (14, 66)

            def eye(u, t):
                x = start + (end - start) * u
                k = max(0.00001, sin(u * pi))
                base = 1644 + 12 * u**2 if secondary else 1660 + 11 * u
                top, bottom = (3.8, 2.3) if secondary else (8.4, 6.5)
                z = base + (top * t - bottom * (1 - t)) * k**0.83
                d = (2.1 if secondary else 5.2) * k**0.88 * (0.59 + 1.64 * t * (1 - t))
                # Form a shallow iris rim, inset pupil and a smooth cornea.
                r = (
                    ((x - (53 if secondary else 37)) / (3.1 if secondary else 7.6)) ** 2
                    + (
                        (z - (1648.6 if secondary else 1665.7))
                        / (3.5 if secondary else 8.8)
                    )
                    ** 2
                ) ** 0.5
                d += (
                    0.74 * exp(-(((r - 1) / 0.12) ** 2)) - 2.4 * exp(-((r / 0.38) ** 4))
                ) * sin(t * pi) ** 0.4
                return front(s * x, z, 0.36 + d)

            step = 78 if not secondary else 50
            grid = [
                [eye((i + 0.01) / (step + 0.02), t / 32) for i in range(step + 1)]
                for t in range(33)
            ]
            eyes.shell(grid if s > 0 else grid[::-1], None, loop=False)
            for top in (True, False):
                arc = grid[-1] if top else grid[0]
                rows = []
                for i, p in enumerate(arc):
                    m = max(0.03, sin(i * pi / step) ** 0.6)
                    w = m * (1.45 if secondary else (3.95 if top else 2.4))
                    d = m * (1.95 if secondary else (4.8 if top else 3.5))
                    rows.append(
                        [
                            p
                            + V(
                                (
                                    0,
                                    -d * cos(j * tau / 16),
                                    w * sin(j * tau / 16)
                                    + (1 if top else -1) * w * 0.48,
                                )
                            )
                            for j in range(16)
                        ]
                    )
                lids.shell(rows if s < 0 else rows[::-1], None, cap=True)
    eyes.done()
    lids.done()


def build():
    face()
    contours()
    gaze()
    crown()


def crown():
    cap = Form("Cropped hair")
    comb = Form("Crest")
    rng = Random(17)
    rows = []
    for j in range(48):
        t = j / 47
        ring = []
        for i in range(168):
            a = i * tau / 168
            c = cos(a)
            edge = (
                1610
                + 122 * (0.5 + 0.5 * c) ** 1.1
                - 9 * max(0, c) ** 46
                + 6 * sin(4 * a) ** 2
            )
            edge -= 25 * exp(-(((c - 0.30) / 0.14) ** 2))
            z = edge + t * (1796 - edge)
            v = surface(a, z)
            thick = (
                2.5
                + 0.22 * sin(63 * a + 0.038 * z)
                + 0.42 * cos(9 * a + 2 * t)
                + 9 * sin(pi * t) ** 2
            )
            v += V((sin(a), -cos(a), 0)) * thick * min(1, 0.14 + j * 0.82)
            v.z += 13 * t * t
            ring.append(v)
        rows.append(ring)
    # Return beneath the scalp at the uneven hairline, then close the base.
    rows.insert(0, [V((x * 0.77, y * 0.77, z + 12)) for x, y, z in rows[0]])
    cap.shell(rows, None, cap=True)
    cap.done()
    roots = []

    def lock(base, mid, end, width, thickness, out):
        p, q, r = V(base), V(mid), V(end)
        roots.append(list(p * 0.001))
        normal = V(out).normalized()
        tangent = (r - p).normalized()
        u = normal.cross(tangent).normalized()
        v = tangent.cross(u).normalized()
        roll = rng.uniform(-0.28, 0.28)

        # The ridge shifts across the lock as the section rotates out to the tip.
        # Recess the base and sweep to one long edge. Short secondary tufts
        # share the same root, which keeps them attached when viewed in profile.
        def point(t, j):
            center = p * (1 - t) ** 2 + q * (2 * t * (1 - t)) + r * t * t
            a = tau * j / 24 + roll * t
            x = cos(a)
            y = sin(a)
            ridge = max(0, y) * (
                0.18 * exp(-(((x - 0.21 + 0.6 * t) / 0.27) ** 2))
                - 0.12 * exp(-(((x + 0.30) / 0.2) ** 2))
            )
            w = max(0.001, (1 - t) ** 1.64 * (1 + 1.57 * t)) * min(1, 0.08 + 7 * t)
            if base[1] < -37:
                center.z -= 7 * (1 - t) ** 2
            center += u * (roll * 8 * sin(t * tau))
            ridge += 0.13 * exp(-(((x + 0.60) / 0.19) ** 2)) * max(0, y)
            x *= 1.04
            y *= 0.86
            return center + (u * (x * width) + v * ((y + ridge) * thickness)) * w

        # A narrow secondary plane continues the flow of the lock past its shoulder.
        if (len(roots) % 4) != 0 and (r - p).length > 58:
            for offset in (3.2, 8.6):
                arc = []
                for ix in range(10):
                    t = 0.16 + 0.075 * ix
                    arc.append(point(t, offset) + v * 0.04)
                comb.tube(
                    arc,
                    [0.08, 0.32, 0.57, 0.64, 0.71, 0.58, 0.43, 0.30, 0.17, 0.02],
                    None,
                    6,
                    1,
                )
        comb.shell(
            [[point(i / 18, j) for j in range(24)] for i in range(19)], None, cap=True
        )

    # Forelocks rise from a low centre and break into broad, swept sections.
    for s, _ in SIDES:
        for origin, mid, tip, w, d in [
            ((79, -16, 1681), (105, -9, 1661), (105, 33, 1639), 14, 10),
            ((76, -29, 1692), (101, -21, 1675), (121, 28, 1667), 18, 12),
            ((75, -40, 1705), (102, -34, 1687), (136, 16, 1695), 23, 16),
            ((71, -49, 1710), (111, -39, 1714), (143, -6, 1735), 22, 17),
            ((62, -54, 1723), (96, -61, 1730), (135, -43, 1761), 24, 18),
            ((56, -63, 1726), (82, -69, 1756), (133, -55, 1783), 20, 14),
            ((36, -79, 1730), (64, -89, 1773), (101, -78, 1807), 26, 16),
            ((18, -83, 1732), (39, -103, 1778), (69, -76, 1822), 19, 15),
            ((3, -83, 1731), (12, -99, 1778), (33, -69, 1828), 16, 12),
        ]:

            def flip(p):
                x, y, z = p
                return (s * x, y, z)

            tip = (
                V(flip(tip))
                + V((0, 7, 6))
                + V((rng.uniform(-5, 5), rng.uniform(-9, 9), rng.uniform(-9, 9)))
            )
            lock(flip(origin), flip(mid), tip, w, d, (s * 0.64, -1, 0.3))
    lock((-6, -83, 1722), (-8, -108, 1771), (-35, -53, 1840), 15, 16, (0, -1, 0.25))
    # Sweep a broken band over the transition between temples and crown.
    for side, _ in SIDES:
        for origin, mid, tip, w, d in [
            ((58, -58, 1712), (90, -55, 1750), (128, 13, 1781), 26, 16),
            ((67, -36, 1704), (109, -29, 1732), (133, 41, 1754), 25, 16),
            ((71, -20, 1688), (101, 8, 1708), (124, 65, 1721), 26, 15),
            ((71, -4, 1670), (103, 20, 1675), (120, 85, 1689), 20, 12),
            ((54, -57, 1733), (76, -43, 1774), (93, -4, 1812), 26, 20),
            ((38, -51, 1751), (41, -65, 1794), (87, -16, 1819), 23, 20),
            ((22, -79, 1723), (53, -95, 1751), (100, -84, 1787), 15, 10),
            ((11, -86, 1726), (15, -107, 1771), (31, -82, 1802), 11, 10),
            ((48, -67, 1720), (73, -82, 1752), (105, -61, 1769), 14, 11),
            ((64, -46, 1699), (95, -45, 1725), (122, -19, 1722), 12, 8),
            ((77, -26, 1681), (103, -16, 1690), (121, -6, 1692), 12, 8),
            ((72, -20, 1681), (96, -8, 1660), (99, 12, 1643), 14, 9),
        ]:

            def mirror(v):
                return V((side * v[0], v[1], v[2]))

            tip = mirror(tip) + V(
                (rng.uniform(-4, 4), rng.uniform(-12, 14), rng.uniform(-10, 7))
            )
            lock(mirror(origin), mirror(mid), tip, w, d, (side, -0.77, 0.12))
    # Fan from the occipital bone up to the whorl.
    for layer, (z, wx, wy, rise, push, n, limit) in enumerate(
        [
            (1658, 77, 90, -38, 40, 12, 1.81),
            (1683, 81, 87, -22, 59, 13, 1.59),
            (1707, 80, 89, 3, 57, 14, 1.42),
            (1735, 75, 79, 28, 60, 13, 1.26),
            (1750, 67, 69, 54, 52, 14, 0.75),
            (1772, 43, 45, 56, 54, 10, 0.15),
        ]
    ):
        for i in range(n):
            a = (
                limit
                + (tau - 2 * limit) * (i + 0.18) / (n - 0.64)
                + rng.uniform(-0.065, 0.065)
            )
            ray = V((sin(a), -cos(a), 0))
            tangent = V((cos(a), sin(a), 0))
            base = V((wx * sin(a), wy * -cos(a) + 7, z + rng.uniform(-4, 4)))
            tip = (
                base
                + ray * (push + rng.uniform(-12, 13))
                + V((0, 12, rise + rng.uniform(-15, 10)))
                + tangent * (rng.uniform(-17, 17) + sin(a) * 33 + 18)
            )
            mid = (
                base.lerp(tip, 0.44)
                + V((0, -8, 17))
                + ray * 18
                + tangent * rng.uniform(-6, 8)
            )
            lock(
                base,
                mid,
                tip,
                rng.uniform(20, 31),
                rng.uniform(14, 19),
                ray + V((0, 0, 0.65 if layer < 3 else 0.03)),
            )
    for j in range(2):
        for i in range(13):
            a = 1.46 + (i + 0.47 * j) * 0.264
            ray = V((sin(a), -cos(a), 0))
            tangent = V((cos(a), sin(a), 0))
            start = ray * 80 + V((0, 6, 1663 + 39 * j + rng.uniform(-9, 8)))
            end = (
                start
                + ray * rng.uniform(48, 75)
                + V((0, 10, rng.uniform(-47, -26) + 37 * j))
                + tangent * rng.uniform(-5, 39)
            )
            lock(
                start,
                start.lerp(end, 0.48) + V((0, 0, 13)) + ray * 21,
                end,
                14,
                9,
                ray + V((0, 0, 0.48)),
            )
    lock((4, 2, 1775), (12, 12, 1818), (17, 44, 1855), 24, 27, (0, -1, 0.6))
    # The whorl flows diagonally across the back of the head.
    for layer in range(2):
        for j in range(10):
            a = 1.97 + 0.244 * (j + 0.53 * layer)
            outward = V((sin(a), -cos(a), 0))
            along = V((cos(a), sin(a), 0))
            base = V(
                (76 * sin(a), 9 - 87 * cos(a), 1712 + 26 * layer + rng.uniform(-8, 8))
            )
            mid = base + outward * 56 + along * 16 + V((0, 0, 7 + layer * 8))
            tip = (
                base
                + outward * rng.uniform(58, 77)
                + along * rng.uniform(28, 54)
                + V((0, 0, rng.uniform(-36, -15) + 22 * layer))
            )
            lock(base, mid, tip, 29, 20, outward + V((0, 0, 0.12)))
    hair = comb.done()
    hair["Root positions"] = roots
