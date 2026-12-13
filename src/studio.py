"""Rebuild the review sequence from project root in a fresh Blender process."""

import sys, math, subprocess
from pathlib import Path
import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
ANGLES = (0, 55, 161)


def compose(scene, theta, head=False):
    cam = scene.camera
    a = math.radians(theta)
    target = Vector((0, 0, 1.663 if head else 0.93))
    cam.location = target + Vector(
        (4 * math.sin(a), -4 * math.cos(a), 0.09 if head else 0.19)
    )
    cam.rotation_euler = (target - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam.data.ortho_scale = 0.474 if head else 2.046
    scene.render.resolution_x = 720 if head else 620
    scene.render.resolution_y = 960 if head else 1260
    bpy.context.view_layer.update()


def build(stage):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.name = "Sukuna | Model review"
    scene.world = bpy.data.worlds.new("Warm paper")
    scene.world.color = (0.795, 0.77, 0.733)
    scene.view_settings.view_transform = "Standard"
    scene.render.engine = "BLENDER_WORKBENCH"
    scene.render.resolution_percentage = 100
    scene.display.render_aa = "16"
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGB"
    sh = scene.display.shading
    sh.color_type = "MATERIAL"
    sh.light = "STUDIO"
    sh.show_specular_highlight = False
    sh.show_object_outline = True
    sh.object_outline_color = (0.018, 0.008, 0.021)
    sh.background_type = "WORLD"
    cam = bpy.data.cameras.new("Model lens")
    cam.type = "ORTHO"
    scene.camera = bpy.data.objects.new("Review camera", cam)
    scene.collection.objects.link(scene.camera)
    if stage == 1:
        import hero_actors

        hero_actors.build("Sukuna")
    if stage >= 2:
        import portrait

        portrait.build()
        if stage >= 3:
            import uniform

            uniform.build()
        if stage >= 4:
            import deform

            deform.bind()
        sh.color_type = "VERTEX"
        sh.light = "FLAT"
        sh.show_object_outline = False
    compose(scene, 0, stage == 2)
    if stage == 5:
        import turntable

        turntable.prepare(scene)
    return scene


def proof(scene, stage):
    work = ROOT / "work"
    work.mkdir(exist_ok=True)
    dest = ROOT / "docs" / "sukuna" / f"{stage:02}.jpg"
    dest.parent.mkdir(parents=True, exist_ok=True)
    frames = []
    for i, angle in enumerate(ANGLES):
        if stage == 4:
            import deform

            deform.pose(scene.objects["Sukuna | Rig"], ("guard", "stride", "reach")[i])
            angle = (-20, 73, 145)[i]
        compose(scene, angle, stage == 2)
        if stage == 4:
            scene.render.resolution_x = 775
            scene.camera.data.ortho_scale = 2.085
        path = work / f"view{stage}-{i}.png"
        scene.render.filepath = str(path)
        bpy.ops.render.render(write_still=True)
        frames += ["-i", str(path)]
    subprocess.run(
        [
            "ffmpeg",
            "-nostdin",
            "-y",
            "-loglevel",
            "error",
            *frames,
            "-filter_complex",
            "hstack=inputs=3",
            "-frames:v",
            "1",
            "-update",
            "1",
            "-q:v",
            "1",
            str(dest),
        ],
        check=True,
    )
    print("Saved", dest)


if __name__ == "__main__":
    stage = int(sys.argv[sys.argv.index("--") + 1])
    if stage == 5:
        import turntable

        if "film" in sys.argv or "quick" in sys.argv:
            turntable.film(bpy.context.scene, "quick" in sys.argv)
        else:
            turntable.save(build(stage))
    else:
        proof(build(stage), stage)
