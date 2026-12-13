"""Pack a silent project for sharing or attach a local soundtrack in a new copy."""

import bpy
from pathlib import Path
import sys


def main():
    args = sys.argv[sys.argv.index("--") + 1 :]
    if len(args) != 2 or args[0] not in ("silent", "attach"):
        raise ValueError("Expected -- silent|attach <new-output.blend>")
    mode, dest = args
    output = Path(dest).resolve()
    if output == Path(bpy.data.filepath).resolve() or output.exists():
        raise FileExistsError(f"Choose a new file name for {output}")
    sc = bpy.context.scene
    if sc.sequence_editor:
        seq = sc.sequence_editor
        for strip in list(seq.strips):
            if strip.type == "SOUND":
                seq.strips.remove(strip)
    for clip in list(bpy.data.sounds):
        if clip.users == 0:
            bpy.data.sounds.remove(clip)
    if mode == "attach":
        wav = output.parent / "media" / "Original.wav"
        if not wav.is_file():
            raise FileNotFoundError(wav)
        editor = sc.sequence_editor_create()
        audio = editor.strips.new_sound("Original • dialogue", str(wav), 1, 1)
        audio.sound.filepath = "//media/Original.wav"
    else:
        assert not bpy.data.sounds
        sc.sync_mode = "FRAME_DROP"
    if mode == "attach":
        sc.sync_mode = "AUDIO_SYNC"
    bpy.ops.wm.save_as_mainfile(
        filepath=str(output), compress=True, relative_remap=False, copy=True
    )


if __name__ == "__main__":
    main()
