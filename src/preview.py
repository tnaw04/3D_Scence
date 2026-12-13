from assemble import check, part, transcode, info
import cv2
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import numpy as np
from shotlist import SHOTS


def pilot():
    intro = part(1920, 0, 561)
    fire = part(1920, 16715, 17060)
    check(intro, 1920, 561)
    check(fire, 1920, 345)
    filters = (
        "[0:v]trim=end_frame=360,setpts=PTS-STARTPTS[v0];"
        "[1:v]trim=start_frame=25:end_frame=325,setpts=PTS-STARTPTS[v1];"
        "[2:a]asplit=2[a][b];"
        "[a]atrim=end=6,asetpts=PTS-STARTPTS,afade=t=out:st=5.94:d=0.06[a0];"
        "[b]atrim=start=279:end=284,asetpts=PTS-STARTPTS,afade=t=in:d=0.06,afade=t=out:st=4.90:d=0.1[a1];"
        "[v0][a0][v1][a1]concat=n=2:v=1:a=1[v][audio]"
    )
    transcode(
        "-threads",
        3,
        "-i",
        intro,
        "-threads",
        3,
        "-i",
        fire,
        "-i",
        "media/Original.wav",
        "-filter_complex_threads",
        "3",
        "-filter_complex",
        filters,
        "-map",
        "[v]",
        "-map",
        "[audio]",
        "-c:v",
        "libx264",
        "-threads",
        4,
        "-crf",
        16,
        "-preset",
        "veryfast",
        "-c:a",
        "aac",
        "-b:a",
        "192k",
        "-movflags",
        "+faststart",
        "Preview.mp4",
    )
    check("Preview.mp4", 1920, 660)
    print("Preview.mp4 OK")


def compare():
    pairs = [(240, 240), (16753, 373), (16830, 450), (16901, 521), (16992, 612)]
    source = cv2.VideoCapture("work/guide.mp4")
    film = cv2.VideoCapture("Preview.mp4")
    w, h = 640, 290
    result = Image.new("RGB", (2 * w + 20, 74 + len(pairs) * (h + 10)), (16, 19, 25))
    draw = ImageDraw.Draw(result)
    bold = ImageFont.truetype(
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 23
    )
    font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 17)
    draw.text((10, 22), "Video gốc", font=bold, fill="#e4e9f0")
    draw.text((655, 22), "Blender 3D", font=bold, fill="#e4e9f0")
    for j, (a, b) in enumerate(pairs):
        for k, (vid, index) in enumerate([(source, a), (film, b)]):
            vid.set(cv2.CAP_PROP_POS_FRAMES, index)
            ok, img = vid.read()
            assert ok
            im = Image.fromarray(cv2.cvtColor(img, cv2.COLOR_BGR2RGB))
            im = im.crop(
                (0, round(im.height * 0.099), im.width, round(im.height * 0.901))
            ).resize((w, h), Image.Resampling.LANCZOS)
            y = 66 + j * (h + 10)
            result.paste(im, (5 + 645 * k, y))
        label = f"{a // 3600:02}:{a // 60 % 60:02}.{a % 60 * 1000 // 60:03}"
        draw.rectangle((5, y, 116, y + 30), fill="#101319")
        draw.text((12, y + 4), label, font=font, fill="#e6e8ec")
    result.save("Review.jpg", quality=94)


if __name__ == "__main__":
    pilot()
    compare()
