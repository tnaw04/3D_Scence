"""Stage the shot list in Blender, one shared cast and one editable camera."""

import bpy, sys, math, time, os
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BASE / "src"))
from mathutils import Vector as V, Euler
from math import sin, cos, pi, tau
import sets, effects, layout
from motion import Player, euler, unit, pos
from shotlist import SHOTS
from lines import LINES


def mix(a, b, u):
    return a + (b - a) * u


def line(a, b, u):
    return V(a).lerp(V(b), u)


def build():
    global S, J, stages, pet, fx, cam, scene, key, rim, light
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.name = "Sukuna vs Jogo | Cutscene"
    scene.world = bpy.data.worlds.new("Tokyo | Midnight")
    scene.world.color = (0.005, 0.009, 0.019)
    scene.render.resolution_x = 3840
    scene.render.resolution_y = 2160
    scene.render.resolution_percentage = 100
    scene.render.fps = 60
    scene.frame_start = 1
    scene.frame_end = 19957
    scene.render.engine = "BLENDER_WORKBENCH"
    scene.display.shading.light = "STUDIO"
    scene.display.shading.color_type = "MATERIAL"
    scene.display.shading.show_object_outline = True
    scene.display.shading.object_outline_color = (0.009, 0.004, 0.012)
    scene.view_settings.view_transform = "Standard"
    scene.sync_mode = "AUDIO_SYNC"
    stages = [sets.corridor(), sets.city(), sets.ground(False), sets.ground(True)]
    tree, pet = sets.forest()
    stages.append(tree)
    stages[0].location.x = 1.30
    props()
    S, J = Player("Sukuna"), Player("Jogo")
    for actor in [S, J]:
        coll = bpy.data.collections.new("CAST | " + actor.name)
        scene.collection.children.link(coll)
        for o in [actor.root, *actor.root.children_recursive]:
            for old in list(o.users_collection):
                old.objects.unlink(o)
            coll.objects.link(o)
            if o.type == "EMPTY":
                o.empty_display_size = 0.035
    fx = effects.make()
    cam = layout.add_cam(scene, (0, -3, 1), (0, 0, 1))
    layout.views(scene, cam)
    key = layout.lamp("Key • night", (-2, -2, 3), (0.59, 0.73, 1), 160, 2)
    rim = layout.lamp("Rim • skyline", (1, 3, 3), (0.37, 0.61, 1), 340, 1)
    light = layout.lamp("Flame reflection", (0, 0, 1), (1, 0.15, 0.03), 0, 0.3)
    scene.sequence_editor_create().strips.new_sound(
        "Original • dialogue", str(BASE / "media/Original.wav"), 1, 1
    )
    scene.render.use_sequencer = False
    scene.render.use_compositing = False
    scene.render.image_settings.file_format = "PNG"
    scene.render.filepath = "//work/preview/"
    scene["Instructions"] = (
        "Space • Play   |   Numpad 0 • Camera   |   Ctrl PgUp/PgDn • Markers   |   SCRUB: 16766, 16934, 17287"
    )
    scene["English captions"] = "//media/English.srt"
    scene["Final grade"] = (
        "Render via src/render.py. Studio preview uses native workbench lighting."
    )
    scene["End of combat"] = 17873


def props():
    global car, cans, tree_top
    m = sets.Model()
    m.box((0, 0, 0.69), (1.84, 4.3, 0.72), "677285")
    m.box((0, 0.16, 1.24), (1.67, 2.25, 0.74), "182639")
    m.box((0, 0.16, 1.64), (1.7, 2.29, 0.1), "677285")
    for s in (-1, 1):
        m.box((s * 0.69, -2.17, 0.8), (0.42, 0.1, 0.19), "glow:fff1aa")
        for y in (-1.35, 1.32):
            m.rod((s * 0.76, y, 0.4), (s * 0.99, y, 0.4), 0.41, "0c111b", n=14)
            m.rod((s * 0.76, y, 0.4), (s * 1.0, y, 0.4), 0.24, "44505a", n=14)
    car = m.mesh("Taxi • impact", stages[1])
    m = sets.Model()
    for x, y, col in [
        (-0.17, 0, "476935"),
        (-0.06, -0.03, "b93a39"),
        (0.04, 0.07, "a3badb"),
        (0.20, -0.02, "983933"),
    ]:
        m.rod((x, y, 0), (x, y, 0.155), 0.049, col, n=18)
        m.rod((x, y, 0.154), (x, y, 0.161), 0.047, "a1b3c3", n=18)
        m.rod((x, y - 0.015, 0.162), (x, y - 0.015, 0.163), 0.012, "223647", n=10)
        for z in (0.04, 0.065, 0.072):
            m.rod((x, y, z), (x, y, z + 0.004), 0.05, "ebc49d", n=18)
    cans = m.mesh("Vending • four cans", stages[1])
    import random

    rng = random.Random(62)
    m = sets.Model()
    m.rod((0, 0, -0.8), (0, 0, 5), 0.68, "352629", 0.29, n=14)
    for i in range(29):
        a = i * 2.4
        u = (cos(a) * rng.uniform(1, 3), sin(a) * 2, 3.6 + rng.random() * 3.4)
        v = (u[0] * 1.84, u[1] * 1.93, u[2] + 0.45)
        m.rod((0, 0, 1.67 + rng.random() * 3), u, 0.20, "39291d", 0.12)
        m.rod(u, v, 0.135, "362a22", 0.04)
        m.rock(
            v,
            (1.55, 1.11, 1.3),
            rng.choice(["dce5ab", "fff1cc", "f7ebce", "c2ce8a"]),
            rng,
            0.27,
            10,
            7,
        )
    tree_top = m.mesh("Flowering tree", stages[-1])
    tree_top.location = (0, 15, 0)
    tree_top.scale = (1.12, 1, 1.27)


def place(k, p, size, rot=(0, 0, 0)):
    o = fx[k]
    o.location = p
    o.scale = (size,) * 3 if isinstance(size, (int, float)) else size
    o.rotation_euler = euler(*rot)
    return o


def fire(k, p, size):
    return place(k, p, size, (sin(t * 12) * 8, cos(t * 9) * 11, (t * 202) % 360))


def arc(a, b, r=1):
    o = place("F", a, (r, r, (V(b) - V(a)).length))
    o.rotation_euler = (V(b) - V(a)).to_track_quat("Z", "Y").to_euler()


def camera(p, target, f=40, roll=0, shake=0):
    p = V(p)
    d = V(target) - p
    v = d.to_track_quat("-Z", "Y")
    cam.location = p + V((cos(t * 44), sin(t * 39), sin(t * 61))) * shake
    cam.rotation_euler = (v @ euler(0, 0, roll).to_quaternion()).to_euler()
    cam.data.lens = f


def portrait(
    actor, width=1, yaw=0, elev=0.05, offset=0, down=0.10, f=48, roll=0, shock=0
):
    point = actor.eye() + V((0, 0, -down))
    direction = unit((sin(yaw), -cos(yaw), elev))
    shift = V((cos(yaw), sin(yaw), 0)) * offset * width
    camera(point + direction * width * f / 36 + shift, point + shift, f, roll, shock)


def stage(a, b, env, n, i):
    global t
    t = i / 60
    u = (i - a) / max(1, b - a - 1)
    p = u * u * (3 - 2 * u)
    s = sin(pi * u)
    S.clear()
    J.clear()
    for o in fx.values():
        o.location = (0, 0, -360)
        o.scale = (0.001,) * 3
        o.rotation_euler = euler(0)
    active = {"hall": 0, "night": 1, "ruins": 2, "meteor": 1, "lava": 3, "forest": 4}[
        env
    ]
    for j, g in enumerate(stages):
        g.location.z = 0 if j == active else -600
    car.location = (1, 4, -22)
    car.rotation_euler = euler(0)
    cans.location = (0, 0, -10)
    pet.location = (0, 0.22, -160)
    pet.rotation_euler = euler(0)
    if env == "hall":
        S.pose("cool", t, u, (0, 0, 0), -13)
        if n == "entry":
            camera((-0.12, -4.65 + 0.08 * u, 0.17), (0.008, 0.07, 1.345), 40.0)
        else:
            portrait(S, 0.53 - 0.032 * p, 0.35, -0.23, -0.06, 0.118, 68, -3)
    elif env == "night":
        night(n, u, p, s)
    elif env == "ruins":
        ruin(n, u, p, s)
    elif env == "meteor":
        meteor(n, u, p, s)
    elif env == "lava":
        lava(n, u, p, s)
    else:
        woods(n, u, p, s)
    active_fire = max((o for k, o in fx.items() if k in "ABC"), key=lambda q: q.scale.x)
    light.location = active_fire.location
    light.data.energy = (
        min(20000, active_fire.scale.x * 480) if light.location.z > -100 else 0
    )
    focus = cam.location + cam.rotation_euler.to_matrix() @ V((0, 0, -2.6))
    key.location = focus + V((1.8, -2.4, 2))
    rim.location = focus + V((0, 2, 2))
    hot = env in ("lava", "meteor") or 4200 < i < 7000
    key.data.color = (1, 0.33, 0.16) if hot else (0.52, 0.78, 1)
    rim.data.color = (1, 0.16, 0.03) if hot else (0.35, 0.8, 1)


def night(n, u, p, s):
    z = 24
    if n == "escape":
        J.pose("fall", t, u, (-2 + 5 * u, 3, 26 - 8 * u), 65, -35, 56 * u)
        camera((1, -8, 18 + 5 * u), (1, 3, 26 - 8 * u), 39, -42 * u)
    elif n in [
        "tower",
        "street",
        "glass",
        "window",
        "glassfire",
        "rooftops",
        "road",
        "horizon",
        "tower2",
        "passage",
        "distant",
    ]:
        ny = n in ["glass", "window", "glassfire", "rooftops", "tower2"]
        x = 2 if ny else 0
        h = 17 if ny else 37
        if n == "road":
            h = 54
        if n == "passage":
            h = 4
        camera(
            (x, -8 + 10 * u, h - 4 * u),
            (8 if ny else 1, 6, h + (-18 if n == "road" else 4 if ny else -5)),
            28 + 12 * p,
            25 if ny else -12,
        )
        if n in ["window", "glassfire", "rooftops", "street"]:
            fire("A", (6, -8 + 18 * u, 16 + 2 * u), (1, 3, 3 + 3 * p))
            arc((5, -21, 18), (5, 7, 18), 3)
        if n in ["distant", "passage"]:
            S.pose("rush", t, u, (4 - 8 * u, 1, h - 1), -90, -39)
    elif n in [
        "drop",
        "dodge",
        "throw",
        "hands",
        "ignite",
        "palms",
        "jattack",
        "scream",
        "roar",
        "hurt",
        "skid",
        "volcano",
        "tumble",
        "blown",
        "hit",
        "crash",
        "cascade",
        "pin",
    ]:
        aerial = n not in ["scream", "roar", "skid", "hurt", "volcano", "hit"]
        h = 24 - 3 * p if aerial else 0
        mode = {
            "hands": "cast",
            "ignite": "cast",
            "palms": "cast",
            "jattack": "cast",
            "scream": "blast",
            "roar": "react",
            "hurt": "react",
            "volcano": "injured",
            "tumble": "fall",
            "pin": "fall",
            "blown": "blow",
            "crash": "blow",
            "hit": "injured",
        }.get(n, "rush")
        roll = 70 + 50 * u if n in ["tumble", "pin", "blown", "crash"] else 0
        J.pose(mode, t, u, (0, 0, h), 15, -17 if aerial and not roll else 0, roll)
        width, yaw, el, dn, inc = {
            "hands": (1.3, 3.05, 0.18, -0.04, -0.09),
            "ignite": (1.3, 3.05, 0.17, 0.0, -0.15),
            "scream": (0.95, 0, -0.65, 0.09, 0.14),
            "volcano": (0.73, 3.14, 1.7, 0.02, 0.0),
            "roar": (1.55, -0.1, -0.87, 0.31, 0.0),
            "palms": (1.65, -0.57, -0.36, 0.19, -0.44),
            "jattack": (1.35, 0.46, 0.3, 0.21, -0.57),
            "drop": (1.44, 2.95, -1.6, 0.25, 0.07),
            "pin": (7, -0.5, 2.9, 0.4, -3),
            "dodge": (1.65, -0.59, -0.43, 0.22, -0.36),
            "hurt": (0.92, 0.55, -0.25, 0.15, -0.32),
            "cascade": (9, 0.48, -0.66, 0.4, -4),
            "skid": (5, 0.4, -0.12, 0.26, -3),
            "throw": (1.4, -2.55, 0.25, 0.12, 0.81),
        }.get(n, (1.97, 0.3, 0.21, 0.22, 1.68))
        portrait(J, width + inc * p, yaw + 0.12 * u, el, 0, dn, 31, -roll * 0.27, 0.006)
        if n in ("hands", "ignite"):
            point = (J.palm("L") + J.palm("R")) * 0.5
            camera(point + V((0, 0.32, -0.13)), point, 13, -6)
        if n == "hurt":
            portrait(J, 0.84 - 0.15 * p, 0.44, 0, 0, 0.067, 41)
        if n == "volcano":
            camera((0, -0.31, 2.21), (0, -0.21, 0.91), 62, 5)
        if n == "roar":
            portrait(J, 1.82 - 0.18 * p, -0.1, -0.29, 0, 0.21, 34)
        if n == "dodge":
            portrait(J, 1.62 - 0.27 * p, -0.5, -0.02, 0.05, 0.15, 36, -18)
        if n in [
            "ignite",
            "palms",
            "jattack",
            "cascade",
            "pin",
            "scream",
            "blown",
            "roar",
        ]:
            for side, k in zip("LR", "AB"):
                fire(k, J.palm(side), (0.063 + 0.08 * p) if n != "cascade" else 0.23)
            if n in ("pin", "cascade", "roar", "blown"):
                fire("C", (0, 3.7, h - 0.56), (3.2, 1.1, 2.5))
    elif n in [
        "smoke",
        "cloud",
        "plume",
        "beam",
        "beams",
        "ray",
        "spark",
        "blink",
        "daze",
        "lamp",
    ]:
        camera((0, -10, 16), (0, 2, 22), 33, 7 + u * 14)
        if n in ("smoke", "cloud", "plume"):
            place("H", (0, 0, 21 + 3 * u), 2 + 4 * u, (15, 30, u * 26))
            fire("A", (0, 0, 20), 1.2 + u)
        else:
            arc((-7, 0, 20), (1 + 8 * u, 0, 20), 2.4)
            fire("A", (-4 + 9 * u, 0, 20), 0.31 + 0.46 * s)
            if n == "lamp":
                camera((1, -4, 1.6), (4.35, 4, 5.4), 60, -33)
    elif n in [
        "dive",
        "grin",
        "menace",
        "behind",
        "combo",
        "leap",
        "smile",
        "cross",
        "hallrun",
        "shadow",
        "observe",
        "stand",
        "run",
        "deflect",
        "trapped",
        "burst",
        "impact",
        "impact2",
    ]:
        h = 0 if n in ("run", "observe", "hallrun", "shadow", "stand", "burst") else 22
        if n in ("hallrun", "shadow"):
            stages[1].location.z = -600
            stages[0].location.z = 0
        mode = {
            "shadow": "cool",
            "hallrun": "rush",
            "grin": "cool",
            "smile": "cool",
            "cross": "rise",
            "stand": "cool",
            "observe": "cool",
            "run": "cool",
            "deflect": "guard",
            "trapped": "guard",
            "menace": "cool",
            "behind": "cool",
        }.get(n, "punch")
        S.pose(mode, t, u, (0, 0, h), -11, -33 if mode == "punch" else 0)
        w, yaw, el, down, inc = {
            "menace": (0.49, 0.15, -0.42, 0.045, -0.11),
            "grin": (0.61, 0.24, -0.58, 0.07, -0.11),
            "behind": (1.13, 2.99, -0.07, 0.0, -0.21),
            "smile": (0.30, 0.32, -0.12, 0.084, -0.02),
            "dive": (2.4, 0.15, -0.12, 0.22, -0.79),
            "shadow": (6, 0.2, -0.11, 0.31, -1.8),
            "hallrun": (3, 0.2, -0.15, 0.53, -1),
            "cross": (4.3, 0.05, -0.16, 0.65, -0.8),
            "run": (18, 0.11, 1.8, 0.49, -4),
            "observe": (7, 2.4, -0.25, 0.26, -2),
            "stand": (11, 3.1, -0.08, 0.63, -1),
        }.get(n, (5.8, 0.51 + u * 0.47, 0.2, 0.51, -2.7))
        portrait(S, w + inc * p, yaw, el, 0, down, 34, 15 if mode == "punch" else 0)
        if n in (
            "stand",
            "observe",
            "impact",
            "impact2",
            "cross",
            "trapped",
            "burst",
            "deflect",
            "leap",
        ):
            fire(
                "C",
                (0, (-6 if n in ["stand", "observe"] else 4.8), h - 0.61),
                (2.5 + 1.9 * s, 1.27, 2.7 + 1.22 * s),
            )
            place("D", (0, 0, h + 1), 2 + 6 * p, (u * 65, 56, u * 45))
            if n == "cross":
                arc((-7, 1, h + 1), (7, 1, h + 1), 7)
                arc((0, 1, h - 4), (0, 1, h + 4), 6)
    elif n in (
        "clash",
        "punch",
        "above",
        "chase",
        "freefall",
        "grab",
        "grab2",
        "fling",
        "plunge",
        "fracture",
    ):
        h = 31 - 14 * u if n in ("freefall", "fling", "plunge", "above") else 23
        q = 0.84 - 0.44 * p if n in ("punch", "clash", "freefall") else 0.46 + u * 0.18
        if n == "fling":
            q = 0.4 + 5 * p
        S.pose(
            "kick" if n in ("combo", "punch", "fling") else "punch",
            t,
            u,
            (-q, 0, h),
            86,
            -22,
            12,
        )
        J.pose(
            "punch" if n in ("punch", "clash") else "fall",
            t,
            u,
            (q, 0, h + 0.19),
            -87,
            -12,
            -15 + 55 * p,
        )
        if n in ("above", "freefall", "fling", "plunge"):
            camera((0, -3, h + 10 - 6 * p), (0, 0, h + 0.96), 23, 27 + u * 58)
        elif n in ("grab", "grab2"):
            portrait(J, 1.2 - 0.38 * u, -0.95, 0.55, 0, 0.09, 37, 21)
        else:
            camera(
                (0.18 - u * 0.45, -3.65 + 1.1 * p, h + 1.06),
                (0, 0, h + 1.22),
                27,
                6 + 6 * u,
                0.008,
            )
        if n in ("clash", "punch", "fracture"):
            fire("A", J.palm("L"), 0.18 + 0.10 * s)
            place("D", (0, 0, h + 1.36), 0.18 + 1.4 * p, (22, 0, u * 17))
    elif n in ("fade", "circle", "cans", "crosswalk", "look"):
        if n == "cans":
            cans.location = (0, 0, 0)
            camera((0.28, -0.55, 0.56), (0, 0, 0.074), 41, 12)
        elif n in ("crosswalk", "look"):
            S.pose("cool", t, u, (0, 4, 0))
            camera((0, -2 + u, 0.17), (0, 4, 0.31 if n == "crosswalk" else 0.91), 27)
            if n == "look":
                fire("A", (1, 5, 0), 3)
            cans.location = (-0.18, -1.1 + 0.66 * u, 0.044)
            cans.rotation_euler = euler(90, u * 225, 11)
        else:
            J.pose("injured", t, u, (0, 0, -0.27))
            camera((0.01, -0.86, 6 - 1.4 * p), (0, 0, 0.49), 38, -27 * u)
            place("H", (0, 0, -0.15), (3 + 2 * p, 3 + 2 * p, 0.27))
    else:
        # The wall of flame sweeping between office buildings.
        h = 14
        angle = {
            "rain": 0.9,
            "fallfire": -0.7,
            "split": 0.35,
            "explode": -0.29,
            "pillar": -0.1,
            "rupture": -0.91,
            "flare": 0.43,
        }.get(n, 0)
        camera(
            (6 * angle, -17, h + 12 * angle - 6 * u),
            (0, 1, h + 2.6),
            19 + 6 * p,
            21 * u - 15 + angle * 29,
            0.029,
        )
        if n in ("fire_top", "wall", "inferno"):
            camera((1, -5, 49 - 18 * u), (0, 0, h), 26, 12 * u)
        fire("A", (0, 1, h - 6), (4.7, 3.7, 6.9 + 2.6 * s))
        fire("B", (-5, 1, h + 8 - 15 * u), (2, 2, 6))
        fire("C", (5, 1, h + 11 - 16 * u), (2.5, 2.5, 7))
        place("R", (0, 0, h), 3 + 6 * p, (0, 0, t * 20))
        place("D", (0, 0, h), 5 + 5 * p, (u * 78, 32, u * 51))


def ruin(n, u, p, s):
    S.pose("cool", t, u, (0.34, 0.51, 0), -15)
    J.pose("injured", t, u, (-0.22, -0.27, -0.29), 8)
    if n == "moon":
        camera((0.2, -1.84, 0.85), (0.11, 0.28, 5.47 - 3.45 * p), 31, 6)
        stages[2].location.z = 0
        S.root.rotation_euler.z = 3.05
        J.clear()
    elif n in ("boots", "feet"):
        if n == "boots":
            J.clear()
        camera((0.26, -1.16, 0.144), (0.16, 0.16, 0.194), 59 + 8 * p, -6)
    elif n == "floor":
        camera((0, -4, 7 + 0.8 * p), (0, 0, 0.72), 30, -8 * u)
    elif n == "both":
        camera((0.12, -2.33, 1.28), (0.04, 0.02, 1.14), 29 + 3 * p, -4)
    elif n in ("bleeding", "broken", "iris"):
        S.clear()
        if n == "iris":
            portrait(J, 0.405 - 0.12 * p, 0.10, 0.63, 0, 0, 70)
        else:
            portrait(J, 0.86 - 0.23 * p, -0.97, -0.16, -0.08, 0.03, 44, 14)
    else:
        camera((1, -2, 0.7), (0, 0, 0.8), 35 + 6 * p)
    if n in ("dust", "bleeding", "boots"):
        place("H", (-0.8, 0.37, -0.035), (1.25 + u, 0.49, 0.42), (0, 0, 2 + u * 9))


def meteor(n, u, p, s):
    if n == "teeth":
        J.pose("react", t, u)
        portrait(J, 0.41 - 0.096 * p, -0.25, -0.09, 0, 0.076, 67)
        return
    loc = V((0, 4, 20 - 11 * p))
    if n in ("cloudburst", "skyline"):
        loc = V((0, 8, 13))
    size = 7.9 + u * 1.18
    if n == "room":
        size = 0.07
    if n in ("car", "autos", "shock", "shock2", "shock3", "sign", "white", "flash"):
        loc = V((0, 14, 8))
        size = 3.9
    place("M", loc, size, (u * 29, 13 + 22 * u, t * 14))
    place("D", loc, 13 + 6 * p, (u * 78, 33, 60 + u * 59))
    fire("A", loc + V((0, 0, 1)), (size, size, 12))
    if n in ("angle", "approach", "ground", "boulder", "drift"):
        camera(
            (0.35, -5, 0.98 + u),
            (0, 5, 13 - 7 * u),
            22,
            (-65 if n == "angle" else -9) + u * 27,
            0.051,
        )
        if n in ("boulder", "drift"):
            S.pose("cool", t, u, (0, 0, 4), 165)
            camera((0.86, -2.33, 3.95), (0, 1, 5.72), 24, -21 + u * 10)
    elif n in ("car", "autos", "shock", "shock2", "shock3", "sign", "white", "flash"):
        car.location = (2 - 2 * p, 1 + 4 * p, 0.05 + 1.47 * p)
        car.rotation_euler = euler(23 * p, -36 * p, 70 * p)
        az = {
            "car": 1.0,
            "autos": -0.86,
            "shock": -0.4,
            "shock2": 0.61,
            "shock3": -0.08,
            "sign": 0.5,
            "white": -1.0,
            "flash": 0.25,
        }[n]
        camera(
            (az * 4.8, -5 + 3 * u, 2.3 + az * 1.4),
            (1, 4, 1.7),
            27,
            az * 33 - 13 * u,
            0.026,
        )
        fire("B", (0, 12 - 6 * p, 0.12), (2 + 3 * p, 2 + 2 * p, 6))
        place("R", (0, 2, 0.12), 1 + 21 * u)
    elif n == "cloudburst":
        camera((0, -39, 27), (0, 6, 19), 28, 3, 0.09)
        fire("C", (0, 9, 9), 10 + 11 * p)
        place("H", (0, 7, 14), (15, 15, 8))
    elif n == "skyline":
        camera((0, -68, 44), (0, 8, 45), 33)
        fire("C", (0, 17, 10), 20 * (1 - p) + 0.12)
    elif n == "ashes":
        camera((0, -4, 8), (1, 0.6, 41), 20, -24)
        place("H", (0, 2, 24), (5, 5, 13), (0, 0, u * 93))
        fx["M"].location.z = -115
        fx["A"].location.z = -115
    else:
        camera((3, -4, 0.4), (7, 4, 5), 33)


def lava(n, u, p, s):
    if n == "black":
        camera((0, 0, 110), (0, 0, 130))
        return
    if n in ("plain", "overhead", "duel", "groundfire", "horizonfire", "seated"):
        d = 3.35 if n != "seated" else 2.1
        S.pose(
            "sit" if n == "seated" else "charge",
            t,
            u,
            (-d, 0, -0.44 if n == "seated" else 0),
            90,
        )
        J.pose(
            "guard" if n in ("duel", "horizonfire") else "react", t, u, (d, 0, 0), -90
        )
        if n in ("overhead", "groundfire"):
            camera((0.5, -3.1, 32 - 6 * u), (0, 0, 0), 31, 48 - 15 * u)
        elif n == "seated":
            camera((-6, -0.68, 0.74), (-2, 0, 0.69), 29 + 6 * p)
        else:
            wide = 30 if n == "duel" else 25
            camera(
                (0, -wide + 3 * p, 3.1 if n != "plain" else 5),
                (0, 0, 1.7 if n != "plain" else 0.4),
                32,
            )
        if n in ("groundfire", "horizonfire", "duel"):
            fire("A", (-d + 0.59, 0, 1.43), 0.12 + 0.1 * s)
            fire("B", (d - 0.55, 0, 1.08), 0.15 + 0.078 * s)
            arc((-d + 0.55, 0, 1.15), (-d + 0.31, 0, 3.4 + 1.46 * sin(t * 2)), 0.52)
            if n == "groundfire":
                arc((-d, 0, 1.2), (d, 0, 1.18), 0.75 + 3 * p)
                place("R", (0, 0, 0.09), 0.3 + 7 * p)
        return
    if n in (
        "surprise",
        "lookback",
        "down",
        "puzzled",
        "stare",
        "eye",
        "small",
        "counter",
        "pyre",
    ):
        pose = {
            "surprise": "react",
            "lookback": "turn",
            "down": "injured",
            "small": "point",
            "counter": "point",
            "pyre": "injured",
        }.get(n, "guard")
        J.pose(
            pose,
            t,
            u,
            (0, 0, -0.26 if n in ("pyre", "down") else 0),
            -7 if n not in ("small", "counter") else 0,
        )
        if n == "surprise":
            portrait(J, 3.1 - 0.57 * p, 0.32, -0.095, 0, 0.41, 45, -8)
        elif n in ("lookback", "down"):
            portrait(J, 1.28 - 0.19 * p, 0.67, 0.15, 0.08, 0.12, 54)
        elif n in ("puzzled", "stare", "eye"):
            w = {"puzzled": 0.82, "stare": 0.58, "eye": 0.34}[n]
            portrait(J, w - 0.046 * p, -0.24, 0.082, -0.04, 0.026, 72, 8)
        elif n == "pyre":
            camera((0, -1.6 - 7.9 * p, 1.44), (0, 0, 0.67), 42, -1)
            for x, k in zip([-0.24, 0.24, 0.1], "ABC"):
                fire(
                    k,
                    (x, 0.09 if k == "C" else -0.085, 0.12),
                    (0.29, 0.29, 0.81 + s * 0.19),
                )
            place("R", (0, 0, 0.012), 0.83 + 0.19 * s)
        else:
            h = J.palm("L", 0.11)
            fire("A", h + V((0.043, -0.031, -0.057)), 0.024 + 0.005 * p)
            if n == "small":
                camera(
                    h + V((-0.090, -0.354, -0.026)), h + V((0.013, 0, -0.025)), 33, 44
                )
            else:
                camera((0.127, -1.04 - 0.040 * p, 1.19), (0.087, -0.19, 1.179), 31.5, 0)
                J.head.rotation_euler.z = -0.07
                J.head.rotation_euler.x = 0.44
        return
    if n in ("silent", "ember", "filaments", "sparks", "clouds"):
        camera((0, -3, 4 + u), (0, 3, 12 - 6 * p), 26, 4)
        if n == "clouds":
            place("H", (0, 4, 12 + 4 * p), (5, 5, 9), (0, 0, 80 * u))
        if n == "sparks":
            camera((0, -9, 2.9), (0, 1, 7.1 - 5.35 * u), 32)
        if n in ("ember", "filaments"):
            place("D", (0, 0, 7.9), (1.5, 1.5, 1.6), (66, 0, u * 47))
            fire("A", (0.15, 0, 7.9), 0.016 + 0.079 * p)
            camera((0, -1.51, 7.86), (0.03, 0, 7.9), 51)
        return
    kind = {
        "chin": "sit",
        "profile": "cool",
        "whisper": "cool",
        "palm": "weave",
        "weave": "weave",
        "twist": "weave",
        "separate": "weave",
        "closebow": "bow",
        "draw": "bow",
        "ribbon": "charge",
        "fist": "charge",
    }.get(n, "cool")
    S.pose(kind, t, u)
    if n == "chin":
        portrait(S, 1.48 - 0.23 * u, -0.3, 0.8, -0.07, 0.22, 46, 8)
    elif n == "profile":
        portrait(S, 1.34 - 0.11 * u, -1.04, -0.04, -0.09, 0.21, 47)
    elif n == "whisper":
        portrait(S, 0.34 - 0.04 * u, -0.61, 0, -0.02, 0.074, 72, 5)
    elif n == "eyes":
        portrait(S, 0.29 - 0.036 * u, 0.12, -0.008, 0.012, 0.006, 77, 3)
    elif n == "last":
        portrait(S, 1.36 - 0.14 * p, -0.19, -0.44, 0.025, 0.083, 51, 3)
    else:
        left, right = S.palm("L"), S.palm("R")
        mid = (left + right) * 0.5
        if n in ("closebow", "draw"):
            tip = right + V((-0.088, -0.063, 0.015))
            fire(
                "A",
                tip,
                (0.059, 0.054, 0.07 + 0.016 * s)
                if n == "closebow"
                else (0.034, 0.029, 0.044 + 0.005 * s),
            )
            arc(
                left + V((-0.06, -0.018, 0.01)), tip + V((-0.068, -0.058, 0.008)), 0.144
            )
            fire("B", left, 0.028)
            if n == "closebow":
                camera(
                    right + V((0.15, -0.65, 0.034)),
                    right + V((-0.022, -0.012, 0.012)),
                    41,
                    -3,
                )
            else:
                camera(
                    (-0.783, -1.207 - 0.066 * p, 1.515),
                    (-0.399, -0.335, 1.517),
                    35.4,
                    4,
                )
        elif n == "ribbon":
            for side, k, sign in [("L", "A", 1), ("R", "B", -1)]:
                fire(k, S.palm(side), (0.12, 0.091, 0.14 + 0.13 * s))
                arc(
                    S.palm(side),
                    S.palm(side) + V((sign * (0.43 + 0.78 * p), 0.0, 0.23 + 0.3 * s)),
                    0.45,
                )
            portrait(S, 2.68 - 0.68 * p, -0.43, 0.009, -0.019, 0.37)
        elif n in ("fist", "palm"):
            focus = right + V((0, -0.04, 0))
            fire("A", focus, 0.008 + 0.035 * p)
            camera(focus + V((-0.19, -0.59 + 0.08 * u, 0.22)), focus, 58, -36 + 18 * p)
        else:
            fire("A", mid, 0.045 + 0.028 * s)
            arc(left, right, 0.15 + 0.19 * s)
            fire("B", left, 0.048)
            fire("C", right, 0.044)
            camera(
                mid + V((0.12 * sin(t * 4), -1.14 + 0.16 * s, 0.11)),
                mid,
                53,
                {"weave": 18, "twist": -48, "separate": 59}[n] + 26 * u,
            )


def woods(n, u, p, s):
    if n == "peaks":
        camera((0, -8, 24 + 16 * u), (0, 160, 49 - 10 * u), 36)
    elif n == "cedar":
        camera((-3 + 0.9 * u, -4, 0.37), (0.5, 5, 2.8 + 0.9 * u), 32)
    elif n == "squirrel":
        pet.location = (-0.35 + 0.41 * p, 0.19, 0.30 + 0.1 * s)
        pet.rotation_euler = euler(-12 * s, 8 * sin(t * 9), -43 + 97 * p)
        camera((0, -2.4, 1.12), (-0.21, 0.2, 0.69), 47 + 5 * p)
    elif n in ("trunks", "mist"):
        camera((0, -3, 2 + 6 * u), (0.56, 9, 10 + 12 * u), 22)
    elif n == "grass":
        camera((0, 2, 5.2 + 5 * u), (0, 15, 0.34 + 2.74 * u), 44)
    elif n == "blossom":
        camera((0, 4.7, 1.2 + 1.44 * u), (0, 15, 4.8 + u * 1.46), 28)
    else:
        camera((7.8, 4.1, 1.72), (12, 13, 2.4 + 1.1 * u), 48, 5)


def animate(shots):
    from collections import defaultdict
    import numpy as np

    channels = defaultdict(list)

    def track(o, prop, x, frame):
        v = getattr(o, prop)
        v = (v,) if isinstance(v, (float, int)) else tuple(v)
        channels[o, prop].append((frame,) + v)

    def record(frame, cut):
        for o in [
            *stages,
            cam,
            pet,
            car,
            cans,
            *fx.values(),
            S.root,
            J.root,
            light,
            key,
            rim,
        ]:
            track(o, "location", 0, frame)
        for o in [cam, pet, car, cans, *fx.values(), *S.obj, *J.obj]:
            track(o, "rotation_euler", 0, frame)
        for o in fx.values():
            track(o, "scale", 0, frame)
        track(cam.data, "lens", 0, frame)
        for o in (key, rim):
            track(o.data, "color", 0, frame)
        track(light.data, "energy", 0, frame)

    for a, b, env, n in shots:
        scene.timeline_markers.new(f"{env.upper()} • {n}", frame=a + 1)
        step = (
            5 if b - a < 100 or env in ("night", "meteor") or 15768 <= a < 17060 else 8
        )
        for i in [*range(a, b - 1, step), b - 1]:
            stage(a, b, env, n, i)
            record(i + 1, i == a)
    print("Bake", len(channels), "groups", flush=True)
    for (o, prop), keys in channels.items():
        data = np.array(keys)
        if prop == "rotation_euler":
            data[:, 1:] = np.unwrap(data[:, 1:], axis=0)
        for j in range(1, data.shape[1]):
            vals = data[:, j]
            if np.ptp(vals) < 1e-7:
                continue
            if not o.animation_data:
                o.animation_data_create()
            if not o.animation_data.action:
                o.animation_data.action = bpy.data.actions.new(o.name + " | Blocking")
            curve = o.animation_data.action.fcurves.new(data_path=prop, index=j - 1)
            keep = np.r_[
                True, (np.diff(vals)[:-1] != 0) | (np.diff(vals)[1:] != 0), True
            ]
            points = data[keep][:, [0, j]].astype("f").flatten()
            curve.keyframe_points.add(len(points) // 2)
            curve.keyframe_points.foreach_set("co", points)
            for k in curve.keyframe_points:
                k.interpolation = "LINEAR"
            curve.update()
            if not o.animation_data.action_slot:
                o.animation_data.action_slot = o.animation_data.action.slots[0]
    scene.frame_set(16831)
    scene.timeline_markers.new("GAME OUT", frame=17874)
    scene.timeline_markers.new("OUTRO", frame=18154)
    bpy.context.view_layer.update()
    bpy.context.preferences.filepaths.save_version = 0
    for sound in bpy.data.sounds:
        sound.filepath = "//media/Original.wav"
    out = (
        "work/Pilot-v2.blend"
        if os.getenv("PILOT")
        else os.getenv("OUTPUT_BLEND", "Sukuna-vs-Jogo.blend")
    )
    bpy.ops.wm.save_as_mainfile(
        filepath=str(BASE / out), compress=True, relative_remap=False
    )
    print("SAVED", out, flush=True)


if __name__ == "__main__":
    build()
    shots = (
        SHOTS
        if not os.getenv("PILOT")
        else [shot for shot in SHOTS if shot[0] in [0, 16715, 16765, 16888, 16933]]
    )
    animate(shots)
