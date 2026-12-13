"""Head study for the character turntable. Features conform to the skull surface."""

from atelier import Piece, V, sin, cos, pi, tau, spline, INK, SKIN, SHADE
from math import exp, sqrt, atan2
import random
from bisect import bisect_right

# Height, half width, anterior edge and posterior edge.
PROFILE = list(
    spline(
        [
            (1557, 3, -82, -80),
            (1561, 16, -91, -60),
            (1571, 35, -97, -32),
            (1590, 60, -100, 6),
            (1604, 74, -102, 33),
            (1628, 82, -101, 76),
            (1650, 88, -103, 98),
            (1677, 90, -101, 110),
            (1698, 89, -101, 114),
            (1730, 87, -96, 111),
            (1760, 76, -77, 98),
            (1786, 45, -39, 70),
            (1797, 3, 7, 12),
        ],
        5,
    )
)
ZZ = [p[0] for p in PROFILE]


def section(z):
    i = min(len(ZZ) - 2, max(0, bisect_right(ZZ, z) - 1))
    k = (z - ZZ[i]) / (ZZ[i + 1] - ZZ[i])
    return tuple(a + (b - a) * k for a, b in zip(PROFILE[i][1:], PROFILE[i + 1][1:]))


def relief(x, z):
    # Cheekbone, eye socket, brow, bridge and upper lip form one continuous surface.
    x = abs(x)

    def bump(width, cy, length, center=0):
        return exp(-(((x - center) / width) ** 2) - ((z - cy) / length) ** 2)

    return (
        5.2 * bump(21, 1668, 10, 40)
        - 4 * bump(24, 1682, 8, 39)
        - 3.7 * bump(24, 1646, 13, 46)
        - 10 * bump(8, 1653, 28)
        - 15.8 * bump(8, 1635, 7)
        - 3.1 * bump(11, 1634, 5, 6)
        - 4.5 * bump(27, 1606, 9)
        + 2.4 * bump(20, 1589, 7)
        - 2.1 * bump(15, 1573, 10)
    )


def front(x, z):
    w, a, b = section(z)
    # Flatten the frontal plane, turn the cheek towards the ear at the outer edge.
    f = min(0.99999, abs(x) / w)
    return (a + b) * 0.5 - (b - a) * 0.5 * sqrt(1 - f**2.72) + relief(x, z) * (1 - f**6)


def point(x, z, off=0.6):
    return V((x, front(x, z) - off, z))


def stroke(obj, pts, r, c=INK, d=1.1, s=1, hard=False):
    rs = [r] * len(pts) if isinstance(r, (int, float)) else r
    path = list(spline([(x * s, z, t) for (x, z), t in zip(pts, rs)], 1 if hard else 4))
    pp = []
    ww = []
    for j, (x, z, t) in enumerate(path):
        if j:
            u, v, w = path[j - 1]
            count = max(1, int(max(abs(x - u), abs(z - v)) / 1.45))
            for k in range(1, count):
                a = k / count
                pp.append(point(u + (x - u) * a, v + (z - v) * a, d))
                ww.append(w + (t - w) * a)
        pp.append(point(x, z, d))
        ww.append(t)
    obj.tube(pp, ww, c, 6, 1)


def fill(obj, pts, c=INK, d=1.0, s=1):
    # Narrow tapered polygon strips, with dense samples in the direction of curvature.
    a, b = pts[0], pts[1:]
    for i in range(len(b) - 1):
        rows = []
        for k in range(13):
            u = k / 12
            row = []
            for j in range(9):
                v = j / 8
                vec = [
                    x * (1 - u) + u * ((1 - v) * y + v * z)
                    for x, y, z in zip(a, b[i], b[i + 1])
                ]
                row.append(point(s * vec[0], vec[1], d))
            rows.append(row)
        obj.shell(rows, c, False)


def patch(obj, s, x0, x1, top, low, c, d):
    rows = []
    for j in range(6):
        v = j / 5
        rows.append(
            [
                point(
                    s * (x0 + (x1 - x0) * u / 42),
                    top(u / 42) * (1 - v) + low(u / 42) * v,
                    d,
                )
                for u in range(43)
            ]
        )
    obj.shell(rows, c, False)


def face():
    skin = Piece("Face")
    rows = []
    for j in range(123):
        z = 1557 + 240 * j / 122
        w, a, b = section(z)
        row = []
        for i in range(160):
            t = tau * i / 160
            x = w * sin(t)
            y = front(x, z) if cos(t) >= 0 else (a + b) * 0.5 - (b - a) * 0.5 * cos(t)
            row.append((x, y, z))
        rows.append(row)
    skin.shell(rows, SKIN, cap=True)
    skin.done()
    ear = Piece("Ears")
    ink = Piece("Marks")
    eye = Piece("Eyes")
    mouth = Piece("Lips")
    for s in (-1, 1):
        ear.oval((s * 88, 0, 1638), (16, 14, 32), SKIN)
        ear.oval((s * 92, -9, 1640), (10, 7, 22), SHADE)
        ear.tube(
            [
                (s * x, y, z)
                for x, y, z in [
                    (85, -16, 1652),
                    (93, -14, 1665),
                    (103, -8, 1660),
                    (100, -8, 1642),
                    (92, -13, 1622),
                    (86, -12, 1614),
                ]
            ],
            [1, 3.6, 4, 3.4, 3, 1],
            SKIN,
        )
        ear.tube(
            [
                (s * x, -16, z)
                for x, z in [
                    (90, 1653),
                    (95, 1656),
                    (98, 1648),
                    (90, 1638),
                    (95, 1634),
                    (90, 1627),
                ]
            ],
            [0.3, 1, 1.6, 1.8, 1, 0.1],
            "4f2830",
        )

        def line(pts, r, c=INK, d=1.25, h=False):
            stroke(ink, pts, r, c, d, s, h)

        def plate(pts, c=INK, d=1.0):
            fill(ink, pts, c, d, s)

        # Angular main upper lid, turned-up outside corner.
        up = lambda u: 1660.7 + 8 * u + 11.2 * sin(pi * u) ** 0.86
        lo = lambda u: 1660.7 + 8 * u - 6.45 * sin(pi * u) ** 0.87
        patch(eye, s, 15, 67, up, lo, "fff8ea", 1.36)
        patch(
            eye,
            s,
            15,
            67,
            up,
            lambda u: up(u) - 3.4 * sin(u * pi) ** 0.49,
            "cfa29a",
            1.53,
        )
        line(
            [
                (14, 1660),
                (25, 1668),
                (39, 1674.6),
                (53, 1675.5),
                (67, 1668.7),
                (72, 1669),
            ],
            [0.3, 1.42, 1.9, 1.85, 1.15, 0.05],
            d=2.25,
        )
        line(
            [(17, 1660), (30, 1658), (42, 1658.3), (57, 1662.7), (67, 1668)],
            [0.1, 0.55, 0.9, 0.92, 0.14],
            d=1.98,
        )
        line(
            [(18, 1670), (34, 1679), (53, 1680), (65, 1676)],
            [0.16, 0.72, 0.58, 0.05],
            "673432",
            1.35,
        )
        line([(10, 1661), (11, 1667), (14, 1671)], [0.13, 0.65, 0.08])
        line(
            [(13, 1677), (26, 1682), (46, 1688), (60, 1688), (76, 1684)],
            [0.5, 2.7, 2.4, 1.3, 0.06],
        )
        plate([(8, 1684), (15, 1674), (40, 1684), (66, 1689), (43, 1690), (17, 1681)])
        line([(5, 1686), (8, 1677), (16, 1672)], [0.1, 0.65, 0.06])
        # Inlaid iris rings.
        for x, z, rad in [(37, 1666, 6.64), (55, 1649.3, 3.28)]:
            if rad < 4:
                patch(
                    eye,
                    s,
                    33,
                    71,
                    lambda u: 1645 + 12 * u + 2.45 * sin(pi * u),
                    lambda u: 1645 + 12 * u - 6.2 * sin(pi * u),
                    "fff1de",
                    1.38,
                )
            for k, (r, c) in enumerate(
                [(1, INK), (0.82, "a31438"), (0.60, "f44439"), (0.46, "190e24")]
            ):
                disk = []
                for q in range(6):
                    disk.append(
                        [
                            point(
                                s * (x + rad * r * (q + 0.01) / 5 * cos(a * tau / 32)),
                                z + rad * r * (q + 0.01) / 5 * sin(a * tau / 32),
                                2.23 + 0.22 * k,
                            )
                            for a in range(32)
                        ]
                    )
                eye.shell(disk, c)
            eye.oval(
                (s * x - 1.85, front(s * x, z) - 4.2, z + rad * 0.44),
                (0.18 * rad, 0.44, 0.18 * rad),
                "fffcdb",
                16,
            )
        line(
            [(29, 1645), (43, 1645), (58, 1651), (72, 1658)],
            [0.08, 1.25, 1.1, 0.15],
            d=2.33,
        )
        line(
            [(32, 1645), (48, 1643.6), (60, 1646.2), (72, 1657)],
            [0.15, 0.94, 1.14, 0.12],
            d=2.23,
        )
        line([(48, 1639), (63, 1644), (74, 1655)], [0.06, 0.76, 0.07])
        line([(22, 1653), (34, 1651), (46, 1653)], [0.07, 0.57, 0.05], SHADE)
        # Temple marks, cheek forks, mandibular hooks.
        plate(
            [
                (28, 1636),
                (59, 1635),
                (71, 1640),
                (80, 1650),
                (74, 1637),
                (80, 1630),
                (72, 1633),
                (61, 1630),
            ]
        )
        line(
            [(76, 1639), (69, 1619), (58, 1595), (30, 1585), (22, 1570)],
            [3.4, 2.65, 2.15, 1.85, 0.09],
            h=True,
        )
        plate([(9, 1567), (14, 1584), (21, 1585)])
        plate([(3, 1686), (6, 1707), (13, 1712), (12, 1724), (21, 1709), (10, 1702)])
        line([(4, 1638), (6, 1630), (11, 1627)], [0.12, 0.85, 0.09])
        line([(22, 1641), (34, 1638), (43, 1637)], [0.04, 0.63, 0.05], SHADE)
        for j in range(3):
            line([(56 + 4 * j, 1658 + j), (61 + 4 * j, 1660 + j)], [0.42, 0.06])
    stroke(
        ink,
        [
            (-33, 1648),
            (-17, 1649),
            (-8, 1652),
            (0, 1657),
            (8, 1652),
            (17, 1649),
            (33, 1648),
        ],
        [0.1, 1.7, 2.7, 3, 2.7, 1.7, 0.1],
        INK,
        1.15,
    )
    fill(ink, [(0, 1705), (-3, 1714), (0, 1722), (3, 1714)])
    stroke(ink, [(-1, 1639), (1, 1635), (2, 1631)], [0.15, 0.74, 0.07], INK, 1.38)
    stroke(ink, [(-36, 1607), (-39, 1604), (-38, 1600)], [0.1, 0.96, 0.06])
    # Asymmetrical grin with a slim dark lip and incisors.
    arch = lambda u: 1603 + 8 * u**3.8 + 5.4 * sin(u * pi)
    low = lambda u: 1603 + 8 * u**3.8 - 5.9 * sin(u * pi)
    patch(mouth, 1, -38, 45, arch, low, INK, 1.25)
    patch(
        mouth,
        1,
        -32,
        42,
        lambda u: arch(0.075 + u * 0.89) - 0.82,
        lambda u: low(0.075 + u * 0.89) + 1.25,
        "ffefde",
        1.55,
    )
    for i in range(7):
        u = (i + 1) / 8
        x = -32 + 74 * u
        z = low(0.075 + u * 0.89)
        stroke(mouth, [(x - 1, z + 4), (x, z + 0.7)], [0.03, 0.47], "9a6b6a", 1.91)
    stroke(mouth, [(39, 1617), (45, 1611), (42, 1605)], [0.1, 1.28, 0.1])
    stroke(
        mouth,
        [(-18, 1593), (-4, 1591), (9, 1592), (19, 1595)],
        [0.02, 0.98, 0.88, 0.04],
        SHADE,
    )
    stroke(mouth, [(-13, 1593), (-2, 1593), (9, 1594)], [0.1, 0.62, 0.05], "733a38")
    for p in (ear, ink, eye, mouth):
        p.done()


def hair():
    hair = Piece("Hair")
    lines = Piece("Hair • engraving")
    rng = random.Random(781)
    # Cropped sides follow the skull behind the ears.
    rows = []
    for j in range(33):
        row = []
        for i in range(160):
            a = i * tau / 160
            border = (
                1736
                + 6 * sin(5 * a) ** 2
                - 12 * cos(a * 2) ** 6
                - 67 * (1 - cos(a)) ** 1.28
            )
            border -= 24 * exp(-(((abs(cos(a)) - 0.31) / 0.17) ** 2))
            border = max(1606, border)
            z = border + (1796 - border) * j / 32
            w, fr, back = section(z)
            x = w * sin(a)
            y = (
                front(x, z)
                if cos(a) > 0
                else (fr + back) * 0.5 - (back - fr) * 0.5 * cos(a)
            )
            push = 2.2 + 3 * j / 32 + 0.7 * cos(61 * a)
            row.append((x + push * sin(a), y - push * cos(a), z))
        rows.append(row)
    hair.shell(rows, "48263b")
    for k in range(145):
        a = tau * k / 145
        i = int(k * 160 / 145)
        x, y, z = rows[0][i]
        side = V((sin(a), -cos(a), 0))
        tang = V((cos(a), sin(a), 0))
        base = V((x, y, z))
        lines.tube(
            [
                base + V((0, 0, -rng.uniform(1, 6))),
                base + side * 1.5,
                base + side * 3 + tang * 3 + V((0, 0, rng.uniform(6, 16))),
            ],
            [0.04, 0.8, 0.07],
            rng.choice(["2e192a", "512237", "692b40"]),
            4,
        )
    hair.oval((0, 10, 1745), (99, 112, 70), "cb636c", 60, 30)

    def lock(p, m, q, w, h, normal, tint="ef958e"):
        p, m, q = map(V, (p, m, q))
        norm = V(normal).normalized()
        axis = (q - p).normalized()
        u = norm.cross(axis).normalized()
        v = axis.cross(u).normalized()

        def pt(t, k=0.0, l=0.0):
            center = p * (1 - t) ** 2 + m * (2 * t * (1 - t)) + q * t * t
            radius = max(0.002, (1 - t) ** 1.42 * (0.86 + 1.46 * t))
            return center + u * (k * radius * w * 0.94) + v * (l * radius * h * 0.81)

        # Fine parallel strokes run across the swept facet of each blade.
        rings = []
        for j in range(16):
            t = j / 15
            rings.append(
                [pt(t, cos(tau * k / 12), sin(tau * k / 12)) for k in range(12)]
            )

        def stripe(i, j):
            if i in [6, 7, 8] and tint == "ef958e":
                return "cb636c"
            return tint

        hair.shell(rings, stripe, cap=True)
        for d in (rng.choice([0.45, -0.45]), -0.86):
            start = rng.uniform(0.03, 0.19)
            length = rng.uniform(0.42, 0.79) if d > -0.8 else 0.90
            pts = []
            for i in range(10):
                t = start + (length - start) * i / 9
                k = d + 0.16 * sin(pi * t)
                pts.append(pt(t, k, sqrt(1 - k * k) + 0.028))
            lines.tube(
                pts,
                [0.04 + 0.49 * sin(pi * i / 9) for i in range(10)],
                "662b40" if tint != "48263b" else "2b1628",
                5,
                1,
            )

    # Front crest. Each spine has a different point of origin, lean and length.
    for s in [-1, 1]:
        for a, b, c, w in [
            ((70, -10, 1687), (99, 2, 1664), (99, 23, 1645), 12),
            ((68, -32, 1704), (99, -19, 1682), (115, 5, 1667), 14),
            ((77, -44, 1711), (103, -18, 1705), (132, 4, 1701), 18),
            ((72, -55, 1721), (109, -46, 1734), (140, -25, 1741), 19),
            ((59, -68, 1734), (88, -66, 1765), (127, -65, 1780), 20),
            ((49, -76, 1737), (69, -81, 1775), (111, -64, 1788), 18),
            ((29, -88, 1736), (52, -78, 1782), (98, -75, 1810), 23),
            ((7, -92, 1737), (14, -93, 1780), (64, -89, 1825), 18),
            ((-4, -82, 1737), (11, -99, 1791), (14, -60, 1821), 16),
        ]:

            def mirror(point):
                return (point[0] * s, point[1], point[2])

            q = V(mirror(c)) + V(
                (rng.uniform(-6, 5), rng.uniform(-7, 9), rng.uniform(-9, 7))
            )
            lock(
                V(mirror(a)) + V((-s * 7, 8, 0)),
                mirror(b),
                q,
                w,
                11,
                (s * 0.36, -1, 0.18),
                "ef958e" if a[2] > 1704 else "cb636c",
            )
    for level, (z, rx, ry, delta, height, count) in enumerate(
        [
            (1656, 87, 97, 24, -34, 17),
            (1689, 88, 101, 41, -22, 19),
            (1720, 91, 98, 48, 7, 18),
            (1745, 86, 97, 47, 36, 16),
            (1760, 70, 77, 52, 54, 15),
            (1779, 46, 57, 51, 56, 11),
            (1785, 22, 28, 43, 63, 7),
        ]
    ):
        for j in range(count):
            a = tau * (j + 0.3 * level) / count + rng.uniform(-0.07, 0.07)
            if level < 2 and cos(a) > -0.20:
                continue
            if level < 4 and cos(a) > 0.47:
                continue
            side = V((sin(a), -cos(a), 0))
            tangent = V((cos(a), sin(a), 0))
            base = V((rx * sin(a), ry * -cos(a) + 9, z + rng.uniform(-9, 7)))
            tip = (
                base
                + side * (delta + rng.uniform(-7, 12))
                + tangent * rng.uniform(-23, 19)
                + V((0, 7 + level * 1.5, height + rng.uniform(-13, 11)))
            )
            mid = base.lerp(tip, 0.46) + V((0, -12, 17)) + side * 10
            tint = (
                "48263b"
                if level == 0
                else ("cb636c" if level == 1 or rng.random() < 0.14 else "ef958e")
            )
            lock(
                base - side * 23 - V((0, 0, max(0, height * 0.19))),
                mid,
                tip,
                rng.uniform(15, 27),
                rng.uniform(10, 17),
                side + V((0, 0, 0.09 if height > 0 else 0.56)),
                tint,
            )
    # Shorter intermediate locks tie the tips into the calotte.
    for level in range(3):
        for i in range(19):
            a = 1.44 + (i + 0.33 * level) * 0.18
            ray = V((sin(a), -cos(a), 0))
            side = V((cos(a), sin(a), 0))
            z = 1669 + level * 34 + rng.uniform(-13, 10)
            p = ray * 79 + V((0, 4, z))
            q = (
                p
                + ray * rng.uniform(35, 56)
                + side * rng.uniform(-23, 18)
                + V((0, 5, level * 26 - 34))
            )
            lock(
                p,
                p.lerp(q, 0.45) + V((0, 0, 19)) + ray * 10,
                q,
                rng.uniform(18, 29),
                12,
                ray + V((0, 0, 0.3)),
                ("48263b", "cb636c", "ef958e")[level],
            )
    # A few secondary flyaways break the larger graphic masses.
    for sign in (-1, 1):
        for x, z, rise, lean in [
            (19, 1750, 66, 65),
            (33, 1745, 32, 78),
            (67, 1719, 20, 77),
            (64, 1712, 3, 77),
            (80, 1696, -20, 39),
        ]:
            lock(
                (sign * x * 0.83, -60, z),
                (sign * (x + lean * 0.38), -95, z + rise * 0.71 + 11),
                (sign * (x + lean), -58, z + rise + rng.uniform(-8, 9)),
                9.6,
                6,
                (0, -1, 0.12),
            )
    # The rear crown sweeps outward from a whorl, covering the back of the scalp.
    for j in range(2):
        for i in range(12):
            a = 2.12 + i * 0.18 + j * 0.07
            ray = V((sin(a), -cos(a), 0))
            tangent = V((-cos(a), -sin(a), 0))
            start = V((0, 9, 1724 + j * 27)) + ray * 86
            mid = start + ray * 55 + V((0, 0, rng.uniform(9, 21)))
            tip = (
                start
                + ray * rng.uniform(39, 62)
                + tangent * rng.uniform(18, 42)
                + V((0, 0, rng.uniform(-34, -16) + 12 * j))
            )
            lock(start, mid, tip, 21, 14, ray, ("cb636c", "ef958e")[j])
    hair.done()
    lines.done()


def throat():
    neck = Piece("Throat")
    rings = []
    for z, w, d, y in spline(
        [
            (1460, 99, 73, 21),
            (1511, 63, 56, 13),
            (1564, 52, 53, 9),
            (1610, 57, 60, 8),
            (1630, 55, 56, 10),
        ],
        5,
    ):
        rings.append(
            [(w * sin(tau * i / 56), y - d * cos(tau * i / 56), z) for i in range(56)]
        )
    neck.shell(rings, SKIN, cap=True)
    for s in [-1, 1]:
        neck.tube(
            [
                (s * 43, -23, 1588),
                (s * 37, -31, 1559),
                (s * 22, -40, 1525),
                (s * 17, -46, 1504),
            ],
            [0.2, 1.4, 1.6, 0.13],
            SHADE,
        )
    neck.done()


def build():
    throat()
    face()
    hair()
