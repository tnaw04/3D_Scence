"""Turnaround for the shape approval pass. Run with --factory-startup."""

from pathlib import Path
from math import radians, cos, sin
import subprocess, sys
import bpy
from mathutils import Vector as V

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
import forms

ANGLES = (0, 38, 90, 180)
OUT = ROOT / "docs" / "clay"
TMP = ROOT / "work" / "clay"


def shading(sh):
    sh.type = "SOLID"
    sh.color_type = "MATERIAL"
    sh.light = "STUDIO"
    sh.studio_light = "studio.sl"
    sh.show_specular_highlight = True
    sh.show_object_outline = False
    sh.show_cavity = True
    sh.cavity_type = "BOTH"
    sh.curvature_ridge_factor = 0.38
    sh.curvature_valley_factor = 1.15
    sh.cavity_ridge_factor = 0.35
    sh.cavity_valley_factor = 1.49
    sh.background_type = "WORLD"


def setup(sc):
    sc.world = bpy.data.worlds.new("Graphite")
    sc.world.color = (0.045, 0.045, 0.045)
    sc.view_settings.view_transform = "Standard"
    sc.render.engine = "BLENDER_WORKBENCH"
    sc.display.render_aa = "16"
    sc.display.matcap_ssao_samples = 24
    sc.display.matcap_ssao_distance = 0.063
    sc.display.matcap_ssao_attenuation = 1.45
    shading(sc.display.shading)
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_mode = "RGB"
    sc.render.resolution_percentage = 100
    sc.render.filepath = "//work/clay/"
    camera = bpy.data.cameras.new("Orthographic")
    camera.type = "ORTHO"
    sc.camera = bpy.data.objects.new("Study", camera)
    sc.collection.objects.link(sc.camera)


def frame(sc, angle, detail=False):
    cam = sc.camera
    z, span, x, y = (1.675, 0.428, 970, 1040) if detail else (0.925, 2.045, 682, 1360)
    a = radians(angle)
    cam.location = V((4 * sin(a), -4 * cos(a), z))
    cam.rotation_euler = (
        (V((0, 0, z)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    )
    cam.data.ortho_scale = span
    sc.render.resolution_x = x
    sc.render.resolution_y = y
    sc.view_layers[0].update()


def build(level):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.name = "02 | Proportions"
    setup(sc)
    forms.body()
    if level == 1:
        forms.skull()
    else:
        import bust

        bust.build()
    if level >= 3:
        import tailor

        plain = sc
        sc = bpy.data.scenes.new("01 | Uniform")
        bpy.context.window.scene = sc
        setup(sc)
        for obj in plain.objects:
            if obj.type == "MESH" and not obj.name.startswith(("Foot.", "Foundation")):
                sc.collection.objects.link(obj)
        tailor.dress()
    frame(sc, 0)
    if level == 4:
        import clay_review

        clay_review.prepare(sc, shading)
    return sc


def sheet(sc, level):
    TMP.mkdir(exist_ok=True, parents=True)
    OUT.mkdir(exist_ok=True, parents=True)
    cmd = ["ffmpeg", "-nostdin", "-v", "error", "-y"]
    for i, angle in enumerate(ANGLES):
        frame(sc, angle, level == 2)
        path = TMP / f"{level}-{i}.png"
        sc.render.filepath = str(path)
        bpy.ops.render.render(write_still=True)
        cmd += ["-i", str(path)]
    subprocess.run(
        cmd
        + [
            "-filter_complex",
            "hstack=inputs=4,format=gray",
            "-frames:v",
            "1",
            "-update",
            "1",
            "-q:v",
            "1",
            str(OUT / f"{level:02}.jpg"),
        ],
        check=True,
    )


if __name__ == "__main__":
    level = int(sys.argv[sys.argv.index("--") + 1])
    if level == 4:
        import clay_review

        mode = sys.argv[sys.argv.index("--") + 2 :]
        if not mode:
            build(level)
            clay_review.save()
        elif mode[0] in ("film", "poster", "quick"):
            clay_review.render(mode[0])
        else:
            raise ValueError("Choose film, poster or quick")
    else:
        sheet(build(level), level)
