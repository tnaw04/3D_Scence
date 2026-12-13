"""Render native UHD frames from the Blender bake into video-only chunks."""

import subprocess, sys, os, time
from pathlib import Path
from render import Render

partial = Path(os.getenv("PART_DIR", "work/parts"))
partial.mkdir(exist_ok=True)


def encode(render, start, end, target):
    w, h = render.w, render.h
    options = [
        "ffmpeg",
        "-nostdin",
        "-v",
        "error",
        "-y",
        "-vaapi_device",
        "/dev/dri/renderD128",
        "-f",
        "rawvideo",
        "-pixel_format",
        "nv12",
        "-video_size",
        f"{w}x{h}",
        "-framerate",
        "60",
        "-i",
        "-",
        "-filter_threads",
        "3",
        "-vf",
        "format=nv12,hwupload",
        "-c:v",
        "h264_vaapi",
        "-qp",
        "19",
        "-bf",
        "0",
        "-g",
        "120",
        "-colorspace",
        "bt709",
        "-color_primaries",
        "bt709",
        "-color_trc",
        "bt709",
        "-an",
        str(target),
    ]
    t = time.monotonic()
    buffers = [
        render.ctx.buffer(reserve=w * h * 3 // 2, dynamic=True) for k in range(4)
    ]
    with subprocess.Popen(options, stdin=subprocess.PIPE, bufsize=1024 * 1024) as proc:
        for i in range(start, end + 2):
            if i < end:
                render.draw(i, buffers[i % 4])
            if i >= start + 2:
                proc.stdin.write(buffers[(i - 2) % 4].read())
            if (i + 1 - start) % 300 == 0:
                print(
                    i + 1,
                    round((i + 1 - start) / (time.monotonic() - t), 2),
                    "fps",
                    flush=True,
                )
        proc.stdin.close()
        if proc.wait() != 0:
            raise RuntimeError(target)
    print(
        target,
        start,
        end,
        "fps",
        round((end - start) / (time.monotonic() - t), 2),
        flush=True,
    )


if __name__ == "__main__":
    size = int(sys.argv[1])
    batch = Render(size, size * 9 // 16, os.getenv("CACHE", "full"))
    for arg in sys.argv[2:]:
        a, b = map(int, arg.split(":"))
        final = partial / f"{size}-{a:05}-{b:05}.mp4"
        if final.exists():
            continue
        temp = final.with_suffix(".tmp.mp4")
        encode(batch, a, b, temp)
        temp.rename(final)
