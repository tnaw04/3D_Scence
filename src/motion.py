from mathutils import Vector as V, Euler, Quaternion
from math import sin, cos, radians, pi, sqrt
from lines import LINES
import bpy

RAD = pi / 180


def euler(x, y=0, z=0):
    return Euler((x * RAD, y * RAD, z * RAD))


def pos(obj):
    world = obj.matrix_basis.copy()
    while obj.parent:
        obj = obj.parent
        world = obj.matrix_basis @ world
    return world


def unit(direction):
    return V(direction).normalized()


def aim(chain, tip, pole, orient):
    # Two-bone IK from the shoulder, pole vector chooses the elbow plane.
    a, b, c = chain
    parent = pos(a.parent)
    p = parent.inverted() @ V(tip) - a.location
    d = unit(p)
    la, lb = b.location.length, c.location.length
    r = max(abs(la - lb) + 0.003, min(p.length, la + lb - 0.0001))
    h = (la * la - lb * lb + r * r) / (2 * r)
    pole = parent.to_3x3().inverted() @ V(pole)
    elbow = d * h + unit(pole - d * pole.dot(d)) * sqrt(max(0, la * la - h * h))
    q = V((0, 0, -1)).rotation_difference(unit(elbow))
    a.rotation_euler = q.to_euler()
    v = V((0, 0, -1)).rotation_difference(unit(d * r - elbow))
    b.rotation_euler = (q.inverted() @ v).to_euler()
    c.rotation_euler = (
        v.inverted() @ parent.to_quaternion().inverted() @ orient.to_quaternion()
    ).to_euler()


class Player:
    def __init__(self, name):
        import actors

        self.root, self.j = actors.build(name)
        self.name = name
        self.s = name == "Sukuna"
        self.height = 1.66 if self.s else 1.27
        self.obj = [self.root, *self.j.values()]
        self.head = self.j["head"]
        self.clear()

    def clear(self):
        self.root.location = (0, 0, -320)
        self.root.rotation_euler = euler(0)
        for o in self.j.values():
            o.rotation_euler = euler(0)

    def eye(self):
        return pos(self.head) @ V(
            (0, -0.11 if self.s else -0.187, 0.143 if self.s else 0.18)
        )

    def palm(self, side, offset=0.114):
        return pos(self.j["hand." + side]) @ V((0, 0, -offset))

    def reach(self, side, tip, rot, pole=None):
        pole = pole or ((1 if side == "L" else -1), 0.15, -0.8)
        aim(
            [self.j[k + "." + side] for k in ("upper", "lower", "hand")],
            tip,
            pole,
            euler(*rot),
        )

    def pose(self, kind, t, u, xyz=(0, 0, 0), yaw=0, pitch=0, roll=0):
        self.root.location = xyz
        self.root.rotation_euler = euler(pitch, roll, yaw)
        j = self.j
        h = sin(t * 2.17)
        k = sin(t * 3.35)
        run = sin(t * 14.4)
        stroke = sin(pi * u)
        p = u * u * (3 - 2 * u)
        speaking = any(a <= t * 60 < b and self.name[0] == s for a, b, s, l in LINES)

        def rot(key, *args):
            j[key].rotation_euler = euler(*args)

        rot("chest", -1.2 + h * 0.85, 0.6 * k, 2 * h)
        rot("head", -3 + h * 2, 1.6 * k, 3 * sin(1.8 * t))
        rot("jaw", (3 + 0.9 * sin(t * 25) + 2.8 * sin(t * 34)) if speaking else 0.15)
        if kind == "cool":
            rot("head", -5 + h, -6 + 2 * k, -12 + 3 * k)
            rot("chest", 1 + 0.6 * h, -2.8, 3)
        if kind == "bow":
            rot("chest", -8 + 2 * h, 3, 12)
            rot("head", -3 + 2 * k, 1, -16)
        if kind in ("rush", "kick", "punch", "fall", "blow"):
            rot("chest", -18 + 3 * k, -8 + 4 * h, 23 - 50 * p)
            rot("head", 15 + 3 * k, 5, 17 * p)
        if kind in ("sit", "kneel"):
            rot("chest", -21 + 1.7 * h, 6, 11)
            rot("head", 9 + 4 * k, -3, 4 + 6 * h)
        if kind in ("react", "blast"):
            rot("head", 7 + 7 * stroke, -2 * k, 6 * h)
            rot("chest", 4 + 4 * stroke, -3, 3 * k)
            rot("jaw", 6 + 1.8 * k)
        if kind == "turn":
            rot("head", -5 + 3 * h, 3, 19 - 49 * p)
            rot("chest", -4 + 1.4 * h, 0, 9 - 25 * p)
        if kind == "injured":
            rot("chest", -25 + 4 * h, 6, 7)
            rot("head", -14 + 10 * p, 4, 8 * sin(t))
        for side, sgn in [("L", 1), ("R", -1)]:
            # Arm swing and wrist articulation, then leg extension and toe angle.
            a, spread, b, bend, w, twist, curl = (
                3 * sgn * h,
                8 + 1.3 * k,
                -10,
                0,
                6,
                0,
                20,
            )
            thigh, knee, splay, ankle = (-3 + sgn * 3, 5, 6, -2)
            if kind == "cool":
                if sgn == 1:
                    a, spread, b, bend, w, twist, curl = 26, 16, -56, 25, 4, 14, 30
                else:
                    a, b, spread = -3, -8, 7
                splay = 9
            elif kind in ("rush", "kick", "punch", "fall", "blow"):
                a = 35 + sgn * 59 * run
                spread = 25 + 16 * sgn * h
                b = -55 - 18 * sgn * run
                curl = 57
                thigh, knee, splay = -38 - 40 * run * sgn, 54 + 17 * sgn * run, 12
                if kind == "kick" and sgn == 1:
                    thigh, knee, splay, ankle = (
                        -98 - 25 * stroke,
                        65 - 60 * stroke,
                        16,
                        14,
                    )
                if kind == "punch" and sgn == -1:
                    a, spread, b = -28 - 55 * stroke, 19, -83 + 81 * stroke
                if kind in ("fall", "blow"):
                    a, b, spread = 34 * sgn * k, -12, 67 + sgn * 24 * stroke
            elif kind == "cast":
                a, spread, b, bend, w, twist, curl = (
                    -53 - 25 * p,
                    26 - 14 * p,
                    -48 + 33 * p,
                    8,
                    -52 + 17 * h,
                    78,
                    4,
                )
                thigh, knee, splay = -18, 22, 14
            elif kind == "blast":
                a, spread, b, bend, w, twist, curl = (
                    -79 - 34 * p,
                    43 - 18 * p,
                    -22,
                    12,
                    -38,
                    55,
                    12,
                )
                thigh, knee, splay = -25, 28, 15
            elif kind == "rise":
                a, spread, b, w, curl = 9, 76 + 8 * sin(pi * u), -9, -10, 5
            elif kind == "charge":
                a, spread, b, bend, w, twist, curl = (
                    -29 - 23 * p,
                    24 + 18 * p,
                    -63,
                    15,
                    3,
                    30,
                    22,
                )
            elif kind == "injured":
                a, spread, b, bend, w, curl = 18, 22, -29, 9, 16, 36
                thigh, knee, splay = -87, 118, 22
            elif kind in ("sit", "kneel"):
                a, spread, b, bend, w, twist, curl = -37, 17, -71, 23, -18, 30, 47
                thigh, knee, splay, ankle = -105 + sgn * 6, 114, 29, -14
            elif kind == "guard":
                a, spread, b, bend, w, curl = -40, 24, -94, 29, 11, 39
            elif kind == "think" and sgn == -1:
                a, spread, b, bend, w, curl = -35, 7, -102, 17, -7, 48
            elif kind == "point" and sgn == 1:
                a, spread, b, w, twist, curl = -71, 9, -16, -51, 68, 2
            rot("upper." + side, a, -sgn * spread, sgn * 6)
            rot("lower." + side, b, sgn * bend, 0)
            rot("hand." + side, w, sgn * 2, sgn * twist)
            rot("thigh." + side, thigh, -sgn * splay, sgn * 6)
            rot("shin." + side, knee)
            rot("foot." + side, ankle)
            for i, f in enumerate(("thumb", "index", "middle", "ring", "pinky")):
                rot(
                    f + "." + side,
                    (i - 2) * (-4 if curl < 13 else -1),
                    sgn
                    * (curl * (0.48 if not i else 1) + i * 1.8 + 2 * sin(t * 5 + i)),
                    0,
                )
        if kind == "cool":
            self.reach(
                "L",
                pos(self.root) @ V((0.169, -0.047, 1.010)),
                (18, 12, yaw + 2),
                (0.95, 0.45, -0.3),
            )
            for i, f in enumerate(("thumb", "index", "middle", "ring", "pinky")):
                rot(f + ".L", -0.8 + i * 0.5, 4, 0)
            if t < 9.35:
                rot("head", -1 + 1.45 * h, -6 + k, 13 + k * 1.6)
                rot("chest", 1 + 0.6 * h, -4.5, -12)
                rot("upper.R", 11, -1, 7)
                rot("thigh.L", -2, -6, 6)
                rot("thigh.R", 8, 2, 9)
        if kind in ("think", "sit"):
            self.reach("R", self.eye() + V((-0.056, -0.065, -0.178)), (-153, -12, 2))
        if kind == "bow":
            rot("chest", -6, 1, -25)
            rot("head", 21 + 3 * h, 12, -12)
            self.reach(
                "R",
                (-0.378 - 0.075 * p, -0.478, 1.436),
                (-103, 0, -48),
                (-1, 0.22, -0.1),
            )
            self.reach(
                "L", (0.07 + 0.095 * p, -0.215, 1.517), (-80, 0, -48), (1, 0.4, -0.04)
            )
            for f in ("index", "middle", "ring", "pinky"):
                rot(f + ".R", 5, -88, -2)
                rot(f + ".L", -2, 68, 0)
            rot("thumb.R", -65, -10, 7)
        if kind == "weave":
            for sign, side in ((1, "L"), (-1, "R")):
                a = t * 3.73 + 0.65
                self.reach(
                    side,
                    (sign * (0.21 + 0.05 * cos(a)), -0.41, 1.38 + 0.16 * sign * sin(a)),
                    (-74 + 48 * sign * cos(a), 62 * sign, 0),
                )
        if kind == "point":
            rot("chest", -5.5, 2.4, -8)
            rot("head", 31 + 1.7 * h, 2, 12)
            self.reach(
                "L", (0.102, -0.401, 1.097), (212 + 8 * p, 0, 90), (-1.0, 0.02, -0.8)
            )
            for i, f in enumerate(("index", "middle", "ring", "pinky")):
                rot(
                    f + ".L",
                    (-17, -2, 14, 37)[i] + 3.5 * p,
                    (8, 3, 17, 24)[i] + 2 * k,
                    0,
                )
            rot("thumb.L", -9, 21, -19)
