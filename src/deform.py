"""Deformation rig. Rest joint locations are in the same millimetres as the tailoring."""

from math import radians
from mathutils import Vector as V, Quaternion, Euler, Matrix
import bpy
from uniform import twist

DIGITS = ("Index", "Middle", "Ring", "Little", "Thumb")
SIDES = ((".L", 1), (".R", -1))


def digit(s, j, t):
    if j == 4:
        v = (s * (310 - 26 * t), -99 - 43 * t + 4 * t * t, 888 - 65 * t)
    else:
        v = (
            s * (324 + 10 * t - (24 + 3 * j) * t * t),
            -111 + 22 * j + (j - 1.6) * 7 * t - 17 * t,
            846 - 2 * j - (83, 88, 80, 66)[j] * t,
        )
    return twist(v, s)


def skeleton():
    arm = bpy.data.armatures.new("Sukuna | Articulation")
    rig = bpy.data.objects.new("Sukuna | Rig", arm)
    bpy.context.scene.collection.objects.link(rig)
    bpy.context.view_layer.objects.active = rig
    rig.select_set(True)
    arm.display_type = "STICK"
    rig.show_in_front = True
    bpy.ops.object.mode_set(mode="EDIT")
    bones = arm.edit_bones

    def add(key, parent, head, tail):
        b = bones.new(key)
        b.head = V(head) * 0.001
        b.tail = V(tail) * 0.001
        if parent:
            b.parent = bones[parent]
        return b

    add("Root", None, (0, 0, 0), (0, 0, 145)).use_deform = False
    add("Hips", "Root", (0, 0, 932), (0, 0, 1030))
    add("Spine", "Hips", (0, 0, 1030), (0, 0, 1230))
    add("Chest", "Spine", (0, 0, 1230), (0, 0, 1460))
    add("Neck", "Chest", (0, 0, 1460), (0, 0, 1585))
    add("Head", "Neck", (0, 0, 1585), (0, 0, 1778))
    for side, s in SIDES:
        socket = (195 * s, 5, 1402)
        elbow = (260 * s, 21, 1171)
        wrist = (311 * s, -52, 922)
        add("Shoulder" + side, "Chest", (40 * s, 0, 1418), socket)
        add("Arm" + side, "Shoulder" + side, socket, elbow)
        add("Forearm" + side, "Arm" + side, elbow, wrist)
        add("Hand" + side, "Forearm" + side, wrist, (324 * s, -78, 840))
        for j, name in enumerate(DIGITS):
            parent = "Hand" + side
            for i, (a, b) in enumerate(((0, 0.45), (0.45, 0.73), (0.73, 1))):
                bone = name + ".0" + str(i + 1) + side
                add(bone, parent, digit(s, j, a), digit(s, j, b))
                parent = bone
        add("Thigh" + side, "Hips", (84 * s, 5, 928), (128 * s, -13, 510))
        add("Calf" + side, "Thigh" + side, (128 * s, -13, 510), (156 * s, 6, 118))
        add("Foot" + side, "Calf" + side, (156 * s, 6, 118), (169 * s, -90, 49))
        add("Toe" + side, "Foot" + side, (169 * s, -90, 49), (189 * s, -167, 35))
    bpy.ops.object.mode_set(mode="OBJECT")
    for b in rig.pose.bones:
        b.rotation_mode = "QUATERNION"
    return rig


def ramp(x, a, b):
    u = max(0, min(1, (x - a) / (b - a)))
    return u * u * (3 - 2 * u)


def weights(name, x, y, z):
    kind, _, side = name.partition(".")

    def pair(a, b, t):
        if t <= 0.0001:
            return {a: 1.0}
        if t >= 0.9999:
            return {b: 1.0}
        return {a: 1 - t, b: t}

    if kind == "Throat":
        if z < 1540:
            return pair("Chest", "Neck", ramp(z, 1470, 1540))
        return pair("Neck", "Head", ramp(z, 1540, 1615))
    if kind == "Hood":
        return {"Chest": 1.0}
    if kind == "Cowl":
        return pair("Chest", "Neck", 0.3 * ramp(z, 1440, 1550))
    if kind == "Tunic":
        if z < 1150:
            return pair("Hips", "Spine", ramp(z, 950, 1125))
        if z < 1320:
            return pair("Spine", "Chest", ramp(z, 1150, 1320))
        return pair(
            "Chest",
            "Shoulder" + (".L" if x > 0 else ".R"),
            0.75 * ramp(abs(x), 107, 201),
        )
    if kind == "Seat":
        return pair(
            "Hips",
            "Thigh" + (".L" if x > 0 else ".R"),
            ramp(abs(x), 9, 104) * ramp(z, 972, 816),
        )
    if not side:
        return {"Head": 1.0}
    side = "." + side

    def mix(a, b, t):
        return pair(a + side, b + side, t)

    if kind == "Sleeve":
        if z > 1300:
            w = 0.84 * ramp(z, 1310, 1464) * ramp(abs(x), 268, 143)
            return mix("Arm", "Shoulder", w)
        return mix("Arm", "Forearm", ramp(z, 1242, 1109))
    if kind == "Forearm":
        if z > 1055:
            return mix("Arm", "Forearm", ramp(z, 1242, 1109))
        return mix("Forearm", "Hand", ramp(z, 959, 892))
    if kind == "Palm":
        return mix("Forearm", "Hand", ramp(z, 959, 892))
    if kind in DIGITS:
        j = DIGITS.index(kind)
        t = ((888 if j == 4 else 846 - 2 * j) - z) / (83, 88, 80, 66, 65)[j]
        if t < 0.25:
            return mix("Hand", kind + ".01", ramp(t, -0.09, 0.13))
        if t < 0.60:
            return mix(kind + ".01", kind + ".02", ramp(t, 0.32, 0.57))
        return mix(kind + ".02", kind + ".03", ramp(t, 0.62, 0.83))
    if kind == "Leg":
        if z > 800:
            return pair("Thigh" + side, "Hips", ramp(z, 837, 979))
        if z > 332:
            return mix("Calf", "Thigh", ramp(z, 424, 596))
        return mix("Foot", "Calf", ramp(z, 107, 188))
    if kind == "High top":
        if y < -60:
            return mix("Foot", "Toe", ramp(y, -67, -120))
        return mix("Foot", "Calf", ramp(z, 107, 188))
    raise KeyError(name)


def bind():
    rig = skeleton()
    for obj in list(bpy.context.scene.objects):
        if obj.type != "MESH":
            continue
        groups = {}
        obj.parent = rig
        for v in obj.data.vertices:
            wt = weights(obj.name, *(v.co * 1000))
            for key, w in wt.items():
                if key not in groups:
                    assert key in rig.data.bones, key
                    groups[key] = obj.vertex_groups.new(name=key)
                groups[key].add([v.index], w, "REPLACE")
        deform = obj.modifiers.new("Skin | dual quaternion", "ARMATURE")
        deform.object = rig
        deform.use_deform_preserve_volume = True
    bpy.context.view_layer.update()
    return rig


def pose(rig, style):
    """Author rotations about rest-space axes, then carry them into their bone bases."""
    bones = rig.pose.bones
    for b in bones:
        b.matrix_basis = Matrix.Identity(4)

    def rotate(name, x=0, y=0, z=0, q=None):
        b = bones[name]
        a = b.bone.matrix_local.to_quaternion()
        rot = (
            q
            if q is not None
            else Euler(tuple(map(radians, (x, y, z)))).to_quaternion()
        )
        b.rotation_quaternion = a.inverted() @ rot @ a

    def grasp(suffix, power):
        sign = 1 if suffix == ".L" else -1
        axis = V((0.718, sign * 0.697, 0)).normalized()
        for j, key in enumerate(DIGITS):
            for i, deg in enumerate(([45, 65, 38] if j < 4 else [28, 27, 12])):
                d = (0.85 + j * 0.07) if j < 4 else 0.7
                rotate(
                    key + ".0" + str(i + 1) + suffix,
                    q=Quaternion(axis, radians(deg * power * d)),
                )

    if style == "guard":
        rotate("Spine", -6, 2, 9)
        rotate("Chest", -5, -4, 11)
        rotate("Head", 6, 3, -19)
        rotate("Arm.L", -40, 11, -8)
        rotate("Forearm.L", -92, 5, -16)
        rotate("Arm.R", -28, 17, 13)
        rotate("Forearm.R", -119, 8, 8)
        grasp(".R", 1)
        grasp(".L", 0.92)
    elif style == "stride":
        rotate("Thigh.L", -45, -2, 9)
        rotate("Calf.L", 76, 0, -2)
        rotate("Foot.L", 12)
        rotate("Arm.L", 38, -4, -9)
        rotate("Forearm.L", -17)
        rotate("Arm.R", -36, 14, 11)
        rotate("Forearm.R", -81)
        rotate("Spine", -12, 2, 6)
        rotate("Head", 9, -4, -26)
        grasp(".R", 0.9)
        grasp(".L", 0.27)
    elif style == "reach":
        rotate("Arm.L", -63, -39, 6)
        rotate("Forearm.L", -54, 8, 0)
        rotate("Hand.L", -10, 24, 8)
        rotate("Arm.R", -36, 3, 15)
        rotate("Forearm.R", -86, 32, 4)
        rotate("Thigh.R", -33, 0, 11)
        rotate("Calf.R", 64, 0, -8)
        rotate("Spine", -7, 0, -18)
        rotate("Head", 0, -10, 43)
        grasp(".R", 1)
        grasp(".L", 0.10)
    elif style == "idle":
        rotate("Spine", 1, 2.3, -7)
        rotate("Chest", -3, 1, -7)
        rotate("Head", -2, -8, 17)
        rotate("Arm.L", -7, 1, 15)
        rotate("Forearm.L", -11, 4, 1)
        rotate("Arm.R", -40, -1, 15)
        rotate("Forearm.R", -93, 36, 18)
        rotate("Hand.R", -41, 11, -24)
        grasp(".L", 0.26)
        grasp(".R", 0.8)
        for name in ("Index", "Middle"):
            for i in range(1, 4):
                rotate(
                    name + ".0" + str(i) + ".R",
                    0,
                    12 if i == 2 else 2,
                    -12 if name == "Index" else 0,
                )
    bpy.context.view_layer.update()
