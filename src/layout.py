from pathlib import Path
import sys, bpy
from mathutils import Vector
from math import radians

base = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(base / "src"))
from sets import corridor, city, ground, forest, link


def add_cam(scene, p, t, lens=35):
    data = bpy.data.cameras.new("Cinema • 16:9")
    o = link(bpy.data.objects.new("Camera • " + scene.name, data))
    o.location = p
    o.rotation_euler = (Vector(t) - Vector(p)).to_track_quat("-Z", "Y").to_euler()
    data.lens = lens
    data.clip_start = 0.015
    data.clip_end = 450
    scene.camera = o
    return o


def lamp(name, p, color, power, size, parent=None):
    data = bpy.data.lights.new(name, "POINT")
    obj = link(bpy.data.objects.new(name, data), parent)
    obj.location = p
    data.energy = power
    data.color = color
    data.shadow_soft_size = size
    return obj


def views(scene, cam):
    for screen in bpy.data.screens:
        for a in screen.areas:
            if a.type == "VIEW_3D":
                v = a.spaces.active
                v.overlay.show_overlays = False
                v.shading.type = "SOLID"
                v.shading.color_type = "MATERIAL"
                v.shading.light = "FLAT"
                v.shading.background_type = "WORLD"
                v.clip_start = 0.01
                v.clip_end = 500
                v.region_3d.view_perspective = "CAMERA"
                v.region_3d.view_camera_zoom = 12
                v.region_3d.view_location = (0, 0, 1.3)
                v.region_3d.view_distance = 4
    cam.data.passepartout_alpha = 1.0


def make():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for i, (name, fn, p, t, bg, light, focal) in enumerate(
        [
            (
                "01 • Concourse",
                corridor,
                (0, -4, 1.03),
                (0.56, 1, 1.84),
                25,
                (0.36, 1, 0.62),
                27,
            ),
            (
                "02 • Shibuya",
                city,
                (-3.8, -10, 4.2),
                (3.3, 7, 14.8),
                18,
                (0.42, 0.67, 1),
                19,
            ),
            (
                "03 • Collapse",
                lambda: ground(False),
                (3, -7, 2.1),
                (0, 2, 1),
                27,
                (0.64, 0.79, 1),
                27,
            ),
            (
                "04 • Crater",
                lambda: ground(True),
                (-2, -6, 1.18),
                (0, 4, 0.78),
                19,
                (1, 0.12, 0.025),
                29,
            ),
            (
                "05 • Cedar forest",
                forest,
                (0, -3, 1),
                (0, 0.4, 0.65),
                62,
                (1, 0.88, 0.67),
                48,
            ),
        ]
    ):
        scene = bpy.context.scene if not i else bpy.data.scenes.new(name)
        bpy.context.window.scene = scene
        scene.name = name
        scene.view_settings.view_transform = "Standard"
        scene.world = bpy.data.worlds.new(name)
        scene.world.color = tuple(a * bg * 0.002 for a in light)
        scene.render.fps = 60
        scene.render.resolution_x = 1920
        scene.render.resolution_y = 1080
        scene.render.resolution_percentage = 100
        fn()
        cam = add_cam(scene, p, t, focal)
        lamp("Key", (0, -1, 2.65 if not i else 6), light, 160 if not i else 2300, 1.0)
        lamp("Back", (1, 2, 1.6), light, 85 if not i else 900, 1.2)
        views(scene, cam)
    bpy.context.window.scene = bpy.data.scenes["02 • Shibuya"]
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(base / "Boi-canh.blend"), compress=True)


if __name__ == "__main__":
    make()
