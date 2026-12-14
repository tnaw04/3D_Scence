"""Two models, one orbit, a portrait camera and an optional studio light rig."""

from math import tau
from pathlib import Path
import bpy
import subprocess
from mathutils import Vector as V

ROOT = Path(__file__).resolve().parents[1]
TMP = ROOT / "work" / "clay"
DEST = ROOT / "docs" / "clay"
ALBUM = ROOT / "Sukuna-Clay.blend"


def organize(a, b):
    for label, members in [
        ("01 | Face", ("Skull", "Brows", "Ears", "Eyes", "Lids", "Mouth")),
        ("02 | Hair", ("Cropped hair", "Crest")),
        ("03 | Relief", ("Emblems",)),
        ("04 | Hands", ("Hand.L", "Hand.R")),
    ]:
        grp = bpy.data.collections.new(label)
        for sc in (a, b):
            sc.collection.children.link(grp)
        for name in members:
            obj = a.objects[name]
            grp.objects.link(obj)
            for sc in (a, b):
                sc.collection.objects.unlink(obj)
    for sc, label in [(a, "05 | Uniform"), (b, "05 | Plain suit")]:
        grp = bpy.data.collections.new(label)
        sc.collection.children.link(grp)
        for obj in list(sc.collection.objects):
            if obj.type == "MESH":
                grp.objects.link(obj)
                sc.collection.objects.unlink(obj)
    group = bpy.data.collections.new("06 | Studio")
    for sc in (a, b):
        sc.collection.children.link(group)
    return group


def studio_lights(group, orbit):
    # The lamps travel with the camera for a consistent modelling light.
    for name, position, focus, power, radius in (
        ("Softbox", (-1.65, -2.18, 3.40), 1.28, 177, 1.8),
        ("Edge", (1.48, 1.25, 2.52), 1.17, 250, 1.14),
        ("Bounce", (2.5, -1.30, 1.50), 1.47, 46, 2.05),
        ("Top", (-0.48, 0.18, 3.7), 1.54, 55, 1.25),
    ):
        lamp = bpy.data.lights.new(name, type="AREA")
        lamp.shape = "DISK"
        lamp.size = radius
        lamp.energy = power * 0.30
        obj = bpy.data.objects.new(name, lamp)
        group.objects.link(obj)
        obj.parent = orbit
        obj.location = V(position)
        obj.rotation_euler = (
            (V((0, 0, focus)) - obj.location).to_track_quat("-Z", "Y").to_euler()
        )


def prepare(sc, shading):
    plain = bpy.data.scenes["02 | Proportions"]
    bpy.data.objects.remove(plain.camera, do_unlink=True)
    studio = organize(sc, plain)
    pivot = bpy.data.objects.new("Orbit", None)
    pivot.empty_display_size = 0.04
    studio.objects.link(pivot)
    full = sc.camera
    full.name = "Full length"
    studio.objects.link(full)
    sc.collection.objects.unlink(full)
    detail = bpy.data.objects.new("Portrait", full.data.copy())
    studio.objects.link(detail)
    for cam, z, angle, span in [
        (full, 0.928, 0.165, 2.055),
        (detail, 1.577, 0.09, 0.618),
    ]:
        cam.parent = pivot
        cam.location = (0, -4, z + angle)
        cam.rotation_euler = (
            (V((0, 0, z)) - cam.location).to_track_quat("-Z", "Y").to_euler()
        )
        cam.data.ortho_scale = span
        cam.data.passepartout_alpha = 1
        cam.data.clip_end = 30
    studio_lights(studio, pivot)
    # Local occlusion keeps shallow relief readable under the broad Cycles lights.
    mat = bpy.data.materials["Plaster"]
    nodes = mat.node_tree.nodes
    surface = next(n for n in nodes if n.type == "BSDF_PRINCIPLED")
    ao = nodes.new("ShaderNodeAmbientOcclusion")
    ao.location = (-540, 220)
    ao.inputs["Color"].default_value = mat.diffuse_color
    ao.inputs["Distance"].default_value = 0.021
    ao.samples = 5
    mat.node_tree.links.new(ao.outputs["Color"], surface.inputs["Base Color"])
    for f, value in [(1, 0), (193, tau)]:
        pivot.rotation_euler.z = value
        pivot.keyframe_insert("rotation_euler", index=2, frame=f)
    for k in pivot.animation_data.action.fcurves[0].keyframe_points:
        k.interpolation = "LINEAR"
    for scn in (sc, plain):
        scn.camera = full
        scn.frame_start = 1
        scn.frame_end = 192
        scn.render.fps = 24
        scn.render.resolution_x = 900
        scn.render.resolution_y = 1440
        scn.render.filepath = "//work/clay/" + ("uniform/" if scn == sc else "base/")
        for f, n in [(1, "Front"), (49, "Left"), (97, "Back"), (145, "Right")]:
            scn.timeline_markers.new(n, frame=f)
        scn["Study"] = (
            "Static form. Change Scene for proportions. Switch off Hair or Relief in the Outliner. Space to orbit."
        )
        scn.render.engine = "CYCLES"
        scn.view_settings.view_transform = "AgX"
        scn.view_settings.look = "AgX - Medium High Contrast"
        scn.cycles.samples = 16
        scn.cycles.use_denoising = True
        scn.cycles.max_bounces = 2
        scn.cycles.diffuse_bounces = 1
        scn.frame_set(1)
    bpy.ops.object.select_all(action="DESELECT")
    bpy.context.view_layer.objects.active = None
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type != "VIEW_3D":
                continue
            space = area.spaces.active
            space.overlay.show_overlays = False
            space.use_local_camera = False
            space.camera = full
            shading(space.shading)
            view = space.region_3d
            view.view_distance = 2.5
            view.view_location = (0, 0, 0.92)
            view.view_perspective = "CAMERA"
            view.view_camera_zoom = 10
    sc.frame_set(1)


def save():
    TMP.mkdir(parents=True, exist_ok=True)
    target = TMP / ALBUM.name
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(
        filepath=str(target), compress=True, relative_remap=False, copy=True
    )
    # Avoid embedding local file-browser history in a public blend.
    data = subprocess.check_output(["zstd", "-dqc", target])
    for loc in (str(Path.home()), "/tmp/"):
        field = loc.encode() + b"\0"
        data = data.replace(field, b"//".ljust(len(field), b"\0"))
    assert b"/home/" not in data
    packed = subprocess.check_output(["zstd", "-5", "-q", "-c"], input=data)
    assert subprocess.check_output(["zstd", "-dqc"], input=packed) == data
    ALBUM.write_bytes(packed)


def render(mode):
    # Three synchronized panels. Workbench is deliberately used for motion to
    # match Solid mode. The stills use the stored softboxes in Cycles.
    DEST.mkdir(exist_ok=True, parents=True)
    frames = TMP / mode
    frames.mkdir(parents=True, exist_ok=True)
    plain = bpy.data.scenes["02 | Proportions"]
    dressed = bpy.data.scenes["01 | Uniform"]
    movie = mode == "film"
    studio = mode == "poster"
    panels = [
        ("base", plain, "Full length", 528),
        ("uniform", dressed, "Full length", 528),
        ("head", dressed, "Portrait", 864),
    ]
    cmd = ["ffmpeg", "-nostdin", "-v", "error", "-y"]
    for index, (key, sc, name, width) in enumerate(panels):
        bpy.context.window.scene = sc
        sc.camera = sc.objects[name]
        sc.render.resolution_x = width
        sc.render.resolution_y = 1080
        sc.render.image_settings.compression = 10
        if not studio:
            sc.render.engine = "BLENDER_WORKBENCH"
            sc.display.render_aa = "8"
            sc.display.matcap_ssao_samples = 16
            sc.view_settings.view_transform = "Standard"
            sc.view_settings.look = "None"
            sc.world.color = (0.041 if index < 2 else 0.024,) * 3
        if movie:
            sc.render.filepath = str(frames / (key + "####"))
            bpy.ops.render.render(animation=True, scene=sc.name)
            cmd += [
                "-framerate",
                "24",
                "-start_number",
                "1",
                "-i",
                str(frames / (key + "%04d.png")),
            ]
        else:
            for f in [17] if studio else [1, 17, 49, 97, 145]:
                sc.frame_set(f)
                sc.render.filepath = str(frames / f"{key}{f:04}.png")
                bpy.ops.render.render(write_still=True, scene=sc.name)
            cmd += ["-i", str(frames / f"{key}0017.png")]
    cmd += ["-filter_complex", "hstack=inputs=3,format=gray,format=yuv420p"]
    if movie:
        cmd += [
            "-frames:v",
            "192",
            "-c:v",
            "libx264",
            "-threads",
            "5",
            "-crf",
            "14",
            "-preset",
            "fast",
            "-movflags",
            "+faststart",
            str(ROOT / "Sukuna-Clay.mp4"),
        ]
    else:
        cmd += [
            "-frames:v",
            "1",
            "-q:v",
            "1",
            "-update",
            "1",
            str(DEST / "04.jpg" if studio else TMP / "quick.jpg"),
        ]
    subprocess.run(cmd, check=True)
