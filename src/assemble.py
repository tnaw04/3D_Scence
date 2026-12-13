"""Verify each independent segment, downsample the game cut and mux the masters."""

from pathlib import Path
import json, os, subprocess, sys, time
from fractions import Fraction

BASE = Path(__file__).resolve().parents[1]
os.chdir(BASE)
PARTS = Path("work/parts")
BREAKS = [
    0,
    561,
    1835,
    3349,
    4387,
    5571,
    6965,
    8133,
    9652,
    10833,
    11614,
    13162,
    14533,
    15769,
    16715,
    17060,
    17873,
    18153,
    19957,
]
RANGES = list(zip(BREAKS, BREAKS[1:]))
VA = [
    "-hwaccel",
    "vaapi",
    "-hwaccel_device",
    "/dev/dri/renderD128",
    "-hwaccel_output_format",
    "vaapi",
    "-extra_hw_frames",
    "20",
    "-threads",
    "2",
]
COLOR = ["-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709"]


def transcode(*args):
    subprocess.run(
        ["ffmpeg", "-v", "error", "-nostdin", "-y", *map(str, args)], check=True
    )


def part(w, a, b):
    return PARTS / f"{w}-{a:05}-{b:05}.mp4"


def info(path):
    return json.loads(
        subprocess.check_output(
            ["ffprobe", "-v", "error", "-show_streams", "-of", "json", str(path)]
        )
    )["streams"]


def check(path, w, count):
    video = info(path)[0]
    assert int(video["nb_frames"]) == count, (path, video.get("nb_frames"), count)
    assert video["width"] == w and video["height"] == w * 9 // 16
    assert video["codec_name"] == "h264" and Fraction(video["avg_frame_rate"]) == 60, (
        path
    )
    assert abs(float(video["duration"]) - count / 60) < 0.001, path


def scale(a, b):
    source = part(3840, a, b)
    check(source, 3840, b - a)
    end = min(b, 17888)
    dest = part(1920, a, end)
    if dest.exists() and dest.stat().st_mtime > source.stat().st_mtime:
        try:
            check(dest, 1920, end - a)
            return
        except (AssertionError, subprocess.CalledProcessError):
            pass
    temp = dest.with_suffix(".tmp.mp4")
    tail = [
        "-frames:v",
        end - a,
        "-an",
        "-c:v",
        "h264_vaapi",
        "-async_depth",
        2,
        "-qp",
        19,
        "-g",
        120,
        "-bf",
        0,
        *COLOR,
        temp,
    ]
    try:
        transcode(
            *VA,
            "-i",
            source,
            "-vf",
            "scale_vaapi=w=1920:h=1080:format=nv12:extra_hw_frames=16",
            *tail,
        )
        check(temp, 1920, end - a)
    except (subprocess.CalledProcessError, AssertionError):
        transcode(
            "-vaapi_device",
            "/dev/dri/renderD128",
            "-threads",
            4,
            "-i",
            source,
            "-filter_threads",
            3,
            "-vf",
            "scale=1920:1080:flags=lanczos,format=nv12,hwupload",
            *tail,
        )
        check(temp, 1920, end - a)
    temp.rename(dest)
    print("checked", dest, flush=True)


def downsample(follow):
    remaining = RANGES[:-1]
    deadline = time.time() + 2400
    while remaining:
        ready = [(a, b) for a, b in remaining if part(3840, a, b).exists()]
        for a, b in ready:
            scale(a, b)
        remaining = [r for r in remaining if r not in ready]
        if remaining and follow:
            if time.time() > deadline:
                raise TimeoutError(remaining)
            time.sleep(6)
        else:
            break


def join(full):
    width = 3840 if full else 1920
    count = 19957 if full else 17888
    concat = PARTS / (str(width) + ".ffconcat")
    paths = ["ffconcat version 1.0"]
    for a, b in RANGES:
        if a >= count:
            break
        seg = part(width, a, min(count, b))
        check(seg, width, min(b, count) - a)
        paths.append("file '" + seg.name + "'")
    concat.write_text("\n".join(paths) + "\n")
    # Rebuild video PTS from integer frames after joining. MP4 chunk durations round to milliseconds.
    out = Path("Full.mp4" if full else "Game.mp4")
    target = Path("work") / out.name
    duration = count / 60
    af = f"atrim=end_sample={count * 800},asetpts=N/SR/TB"
    subs = []
    opt = []
    if full:
        subs = ["-i", "media/English.srt"]
        opt = [
            "-map",
            "2:s",
            "-c:s",
            "mov_text",
            "-metadata:s:s:0",
            "language=eng",
            "-disposition:s:0",
            "default",
        ]
    else:
        af += ",afade=t=out:st=297.88333333:d=0.25"
    transcode(
        "-f",
        "concat",
        "-safe",
        0,
        "-i",
        concat,
        "-i",
        "media/Original.wav",
        *subs,
        "-map",
        "0:v:0",
        "-map",
        "1:a:0",
        *opt,
        "-c:v",
        "copy",
        "-bsf:v",
        "setts=pts=N*256:dts=N*256:duration=256",
        "-video_track_timescale",
        15360,
        "-af",
        af,
        "-c:a",
        "aac",
        "-b:a",
        "192k",
        "-ar",
        "48000",
        "-metadata",
        "title=Sukuna vs. Jogo | " + ("Full" if full else "Game"),
        "-movflags",
        "+faststart",
        target,
    )
    check(target, width, count)
    streams = info(target)
    assert abs(float(streams[1]["duration"]) - duration) < 0.03
    assert streams[1]["codec_name"] == "aac" and len(streams) == (3 if full else 2)
    if full:
        assert (
            streams[2]["codec_name"] == "mov_text"
            and streams[2]["disposition"]["default"] == 1
        )
    target.replace(out)
    print(
        "PASS",
        out,
        width,
        count,
        streams[0]["avg_frame_rate"],
        streams[1]["duration"],
        flush=True,
    )


if __name__ == "__main__":
    for command in sys.argv[1:]:
        if command == "follow":
            downsample(True)
        elif command == "ready":
            downsample(False)
        elif command == "game":
            join(False)
        elif command == "full":
            join(True)
