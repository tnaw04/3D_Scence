"""Camera-only orbit for an editable model and synchronized full + detail film."""

from math import pi, radians
from pathlib import Path
import sys, subprocess
import bpy
from mathutils import Vector as V
import deform

BASE = Path(__file__).resolve().parents[1]


def view(cam, center, height, span):
    cam.location = V((0, -4, center + height))
    cam.rotation_euler = (
        (V((0, 0, center)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    )
    cam.data.ortho_scale = span
    cam.data.passepartout_alpha = 1.0
    cam.data.clip_start = 0.02
    cam.data.clip_end = 50


def prepare(scene):
    scene.name = "Sukuna | 360"
    rig = scene.objects["Sukuna | Rig"]
    deform.pose(rig, "idle")
    layers = {}
    for label in (
        "01   Head & markings",
        "02   Uniform",
        "03   Hands",
        "04   Rig",
        "05   Cameras",
    ):
        group = bpy.data.collections.new(label)
        scene.collection.children.link(group)
        layers[label[:2]] = group
    pivot = bpy.data.objects.new("Orbit | 8 s", None)
    scene.collection.objects.link(pivot)
    pivot.empty_display_size = 0.085
    full = scene.camera
    full.name = "01 | Full"
    detail = bpy.data.objects.new("02 | Detail", full.data.copy())
    scene.collection.objects.link(detail)
    full.parent = detail.parent = pivot
    view(full, 0.925, 0.245, 2.075)
    view(detail, 1.59, 0.019, 0.686)
    for o in list(scene.objects):
        k = o.name.rsplit(".", 1)[0]
        if o == rig:
            j = "04"
        elif o in (pivot, full, detail):
            j = "05"
        elif k in (
            "Face",
            "Lips",
            "Marks",
            "Eyes",
            "Ears",
            "Hair",
            "Hair • engraving",
            "Throat",
        ):
            j = "01"
        elif k in ("Palm", *deform.DIGITS):
            j = "03"
        else:
            j = "02"
        layers[j].objects.link(o)
        scene.collection.objects.unlink(o)
    scene.frame_start = 1
    scene.frame_end = 192
    scene.render.fps = 24
    scene.render.resolution_x = 1080
    scene.render.resolution_y = 1440
    scene.render.filepath = "//work/turn/"
    scene["Review"] = (
        "Space: orbit / Numpad 0: camera. Select Sukuna | Rig and use Pose Mode to edit. Clear pose transforms for the rest mesh."
    )
    scene["Source"] = "Local mesh study, vertex colours. No external textures."
    for fr, label in ((1, "Front"), (49, "Side L"), (97, "Back"), (145, "Side R")):
        scene.timeline_markers.new(label, frame=fr)
    for frame, value in [(1, 0.0), (193, 2 * pi)]:
        pivot.rotation_euler.z = value
        pivot.keyframe_insert(data_path="rotation_euler", index=2, frame=frame)
    for point in pivot.animation_data.action.fcurves[0].keyframe_points:
        point.interpolation = "LINEAR"
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type == "VIEW_3D":
                space = area.spaces.active
                space.overlay.show_overlays = False
                space.shading.type = "SOLID"
                space.shading.light = "FLAT"
                space.shading.color_type = "VERTEX"
                space.shading.background_type = "WORLD"
                space.shading.show_object_outline = False
                space.region_3d.view_distance = 2.45
                space.region_3d.view_location = (0, 0, 0.93)
                space.region_3d.view_perspective = "CAMERA"
                space.region_3d.view_camera_zoom = 10
    scene.frame_set(1)
    bpy.context.view_layer.update()


def save(scene):
    work = BASE / "work"
    work.mkdir(exist_ok=True)
    target = work / "Sukuna.blend"
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(
        filepath=str(target), compress=True, relative_remap=False, copy=True
    )
    # Blender remembers the last file browser location even in a fresh scene.
    source = subprocess.check_output(["zstd", "-qdc", target])
    for local in (str(Path.home()), "/tmp/"):
        key = local.encode() + b"\0"
        source = source.replace(key, b"//".ljust(len(key), b"\0"))
    assert b"/home/" not in source
    payload = subprocess.check_output(["zstd", "-5", "-q", "-c"], input=source)
    assert subprocess.check_output(["zstd", "-dqc"], input=payload) == source
    (BASE / "Sukuna.blend").write_bytes(payload)


def film(scene, quick):
    work = BASE / "work" / "turn"
    work.mkdir(parents=True, exist_ok=True)
    scene.display.render_aa = "8"
    scene.render.image_settings.compression = 12
    for name, obj, width, paper in [
        ("body", "01 | Full", 760, (0.827, 0.802, 0.762)),
        ("head", "02 | Detail", 1160, (0.575, 0.539, 0.516)),
    ]:
        scene.world.color = paper
        scene.camera = scene.objects[obj]
        scene.render.resolution_x = width
        scene.render.resolution_y = 1080
        if quick:
            for f in [1, 30, 49, 80, 97, 145, 171]:
                scene.frame_set(f)
                scene.render.filepath = str(work / f"{name}{f:04}.png")
                bpy.ops.render.render(write_still=True)
        else:
            scene.render.filepath = str(work / (name + "####"))
            bpy.ops.render.render(animation=True)
    if quick:
        return
    command = ["ffmpeg", "-nostdin", "-loglevel", "error", "-y"]
    for name in ["body", "head"]:
        command += [
            "-framerate",
            "24",
            "-start_number",
            "1",
            "-i",
            str(work / (name + "%04d.png")),
        ]
    subprocess.run(
        [
            *command,
            "-filter_complex",
            "hstack=inputs=2,format=yuv420p",
            "-frames:v",
            "192",
            "-c:v",
            "libx264",
            "-crf",
            "15",
            "-threads",
            "5",
            "-preset",
            "fast",
            "-movflags",
            "+faststart",
            str(BASE / "Sukuna-360.mp4"),
        ],
        check=True,
    )
