from math import sin, cos, pi, tau
import random
from sets import Model, group, link


def flame(parent, name="Furnace"):
    rng = random.Random(37)
    m = Model()
    m.rock((0, 0, 0), (0.68, 0.67, 0.71), "fire:ffca16", rng, 0.19, 15, 9)
    for i in range(28):
        angle = tau * i / 28
        x = cos(angle) * rng.uniform(0.48, 0.9)
        y = sin(angle) * rng.uniform(0.48, 0.9)
        length = rng.uniform(0.49, 1.98)
        scale = rng.uniform(0.16, 0.42)
        code = rng.choice(
            ["fire:ff9305", "fire:ffdf49", "fire:ff4e0e", "fire:ff3806", "fire:ffbd24"]
        )
        prev = None
        for j in range(7):
            t = j / 6
            r = (0.05 + sin(pi * (t * 0.85 + 0.15)) ** 0.92) * scale
            if j == 6:
                r = 0.006
            a = angle + 1.3 * t + sin(6 * t + i) * 0.35
            z = length * t - 0.28
            ring = [
                (
                    cos(a) * x * cos(angle)
                    + cos(a) * y * sin(angle)
                    + r * cos(q * tau / 6),
                    sin(a) * (x * cos(angle) + y * sin(angle)) + r * sin(q * tau / 6),
                    z,
                )
                for q in range(6)
            ]
            if prev:
                for q in range(6):
                    m.face([prev[q - 1], prev[q], ring[q], ring[q - 1]], code)
            prev = ring
    return m.mesh(name, parent)


def make():
    root = group("06 | FX • elemental fire")
    f1 = flame(root, "Fire • I")
    f2 = link(f1.copy(), root)
    f2.name = "Fire • II"
    f3 = link(f1.copy(), root)
    f3.name = "Fire • III"
    rng = random.Random(23)
    m = Model()
    for i in range(245):
        r = rng.uniform(0.78, 1.05)
        a = rng.random() * tau
        b = rng.uniform(-1.56, 1.56)
        s = rng.uniform(0.08, 0.24)
        m.rock(
            (r * cos(a) * cos(b), r * sin(a) * cos(b), r * sin(b)),
            (s, s, s),
            rng.choice(["2c1014", "170d14", "480e11", "fire:ed280a"]),
            rng,
            0.31,
            6,
            4,
        )
    m.rock((0, 0, 0), (1, 1, 1), "fire:ff580a", rng, 0.03, 36, 20)
    meteor = m.mesh("Meteor • basalt and incandescent core", root)
    m = Model()
    for i in range(180):
        a = rng.random() * tau
        r = rng.uniform(0.35, 1.5)
        s = rng.uniform(0.006, 0.045)
        z = rng.uniform(-0.45, 0.85)
        m.box(
            (cos(a) * r, sin(a) * r, z),
            (s, s * rng.uniform(0.25, 1.8), s * 1.74),
            rng.choice(["231520", "160f17", "381f28", "spark:ff9c0b", "615654"]),
            (a, 2 * a, z),
        )
    debris = m.mesh("Ejecta • glass and concrete", root)
    m = Model()
    for j in range(4):
        for i in range(113):
            a = tau * i / 113
            b = tau * (i + 1) / 113
            r = 1 + j * 0.018
            m.rod(
                (r * cos(a), r * sin(a), sin(a * 11 + j) * 0.05),
                (r * cos(b), r * sin(b), sin(b * 11 + j) * 0.05),
                0.03 if j else 0.094,
                "fire:ffae09" if j else "fire:ff4d05",
                n=4,
            )
    ring = m.mesh("Expanding front", root)
    m = Model()
    for i in range(70):
        a = rng.uniform(0, tau)
        r = rng.uniform(0.1, 1.2)
        s = rng.uniform(0.07, 0.30)
        m.rock(
            (cos(a) * r, sin(a) * r, rng.uniform(-0.12, 0.42)),
            (s * 1.5, s, s * 1.34),
            rng.choice(["smoke:634658", "smoke:383644", "smoke:28273b"]),
            rng,
            0.10,
            n=8,
            levels=5,
        )
    smoke = m.mesh("Smoke • impact", root)
    m = Model()
    m.rod((0, 0, 0), (0, 0, 1), 0.036, "fire:ffe864", 0.014)
    m.rod((0, 0, 0.8), (0, 0, 1.19), 0.13, "fire:ff9618", 0.0001, n=4)
    for i in range(4):
        a = i * tau / 4
        for j in range(12):
            t = j / 12
            r = 0.145 * (1 - t)
            m.rod(
                (r * cos(a + t * 5), r * sin(a + t * 5), t),
                (r * cos(a + t * 5 + 0.42), r * sin(a + t * 5 + 0.42), t + 0.085),
                0.018,
                "fire:ffc322",
                0.012,
                n=4,
            )
    bolt = m.mesh("Burning arc", root)
    return dict(A=f1, B=f2, C=f3, M=meteor, D=debris, R=ring, H=smoke, F=bolt)
