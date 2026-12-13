"""Reload and inspect timeline and every delivery video, including timestamps."""

import sys, os, json, subprocess
from pathlib import Path

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root / "src"))
os.chdir(root)
from shotlist import SHOTS


def blender_checks():
    import bpy
    from mathutils import Vector

    sc = bpy.context.scene
    print("PROJECT:", bpy.data.filepath)
    assert (sc.frame_start, sc.frame_end, sc.render.fps) == (1, 19957, 60)
    assert sc.camera.data.animation_data.action_slot
    arm = [o for o in sc.objects if o.type == "ARMATURE"]
    assert len(arm) == 2 and all(len(o.data.bones) >= 26 for o in arm)
    assert not bpy.data.movieclips
    if "--silent" in sys.argv:
        assert not bpy.data.sounds
        print("SILENT SHARING COPY")
    else:
        sound = sc.sequence_editor.strips[0]
        assert sound.type == "SOUND" and sound.frame_start == 1
        assert (
            sound.sound.filepath.startswith("//")
            and Path(bpy.path.abspath(sound.sound.filepath)).is_file()
        )
        print("AUDIO", sound.sound.filepath, "FRAMES", sound.frame_final_duration)
    frame_set = {m.frame for m in sc.timeline_markers}
    assert all(a + 1 in frame_set for a, b, e, n in SHOTS)
    for a, b, env, name in SHOTS:
        for frame in (a + 1, (a + b) // 2 + 1, b):
            sc.frame_set(frame)
            assert sc.camera.matrix_world.to_translation().length < 300
            assert 10 <= sc.camera.data.lens <= 105
    for frame, expect in ((171, "Sukuna"), (16831, "Sukuna"), (17000, "Jogo")):
        sc.frame_set(frame)
        obj = sc.objects[expect + ".head"]
        v = sc.camera.matrix_world.inverted() @ obj.matrix_world.translation
        assert v.z < 0 and abs(v.z) < 10, (frame, v)
        print("SUBJECT", frame, expect, "DEPTH", round(-v.z, 2))
    print(
        "PASS", len(SHOTS), "shots", len(sc.objects), "objects", len(arm), "armatures"
    )


def movie_checks():
    import numpy as np
    from assemble import info, check

    for path, w, n in [
        ("Preview.mp4", 1920, 660),
        ("Game.mp4", 1920, 17888),
        ("Full.mp4", 3840, 19957),
    ]:
        check(path, w, n)
        streams = info(path)
        silent_preview = path == "Preview.mp4" and "--silent" in sys.argv
        if silent_preview:
            assert len(streams) == 1
        else:
            assert len(streams) == (3 if w == 3840 else 2)
            assert (
                streams[1]["codec_name"] == "aac"
                and abs(float(streams[1]["duration"]) - n / 60) < 0.03
            )
        if w == 3840:
            assert (
                streams[2]["codec_name"] == "mov_text"
                and streams[2]["disposition"]["default"] == 1
            )
        cmd = [
            "ffprobe",
            "-v",
            "error",
            "-select_streams",
            "v:0",
            "-show_entries",
            "packet=pts",
            "-of",
            "csv=p=0",
            path,
        ]
        pts = np.fromstring(subprocess.check_output(cmd).decode(), sep="\n")
        assert len(pts) == n
        assert np.allclose(
            np.sort(pts),
            np.arange(n) * (int(streams[0]["time_base"].split("/")[1]) / 60),
        )
        audio_duration = "silent" if silent_preview else streams[1]["duration"]
        print("PASS", path, w, n, "frames", streams[0]["duration"], audio_duration)


if __name__ == "__main__":
    if "bpy" in sys.modules:
        blender_checks()
    else:
        movie_checks()
