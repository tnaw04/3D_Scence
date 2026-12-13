"""Build a shot contact sheet and subtitle guide from an analysis copy."""

from pathlib import Path
import numpy as np
import cv2
import sys

work = Path("work")


def sheet(captures, name, width, cols, rows, crop=False):
    h = round(width * (46 if crop else 360) / 640)
    for base in range(0, len(captures), rows * cols):
        sheet = np.zeros(((h + 17) * rows, cols * width, 3), np.uint8)
        for k, (label, img) in enumerate(captures[base : base + rows * cols]):
            x = k % cols * width
            y = k // cols * (h + 17)
            sheet[y : y + h, x : x + width] = cv2.resize(
                img, (width, h), interpolation=cv2.INTER_AREA
            )
            cv2.putText(
                sheet,
                label,
                (x + 4, y + h + 13),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.41,
                (164, 220, 255),
                1,
                cv2.LINE_AA,
            )
        cv2.imwrite(
            str(work / f"{name}-{base // (rows * cols)}.jpg"),
            sheet,
            [cv2.IMWRITE_JPEG_QUALITY, 94],
        )


def scan():
    video = cv2.VideoCapture(str(work / "guide.mp4"))
    frame = 0
    last = None
    stats = []
    masks = []
    previews = []
    while True:
        ok, img = video.read()
        if not ok:
            break
        small = cv2.resize(img[36:310], (112, 48), interpolation=cv2.INTER_AREA)
        if last is not None:
            diff = cv2.absdiff(small, last)
            stats.append(
                (
                    diff.mean(),
                    np.percentile(diff, 78),
                    small.mean(),
                    *small.mean((0, 1)),
                )
            )
        else:
            stats.append((0, 0, small.mean(), *small.mean((0, 1))))
        last = small
        strip = img[313:359]
        mask = (strip.min(2) > 146) & (np.ptp(strip, axis=2) < 55)
        masks.append(np.packbits(mask))
        if frame % 12 == 0:
            previews.append(
                (
                    f"{frame}  {frame / 60:.2f}",
                    cv2.resize(img, (204, 115), interpolation=cv2.INTER_AREA),
                )
            )
        frame += 1
    assert frame == 19957, frame
    video.release()
    np.save(work / "stats.npy", np.array(stats))
    np.save(work / "masks.npy", np.array(masks))
    sheet(previews[::5], "seconds", 190, 7, 8)
    sheet(previews, "action", 184, 8, 9)


def cuts():
    s = np.load(work / "stats.npy")
    signal = s[:, 0] * 0.72 + s[:, 1] * 0.28
    hits = []
    for i in range(3, len(signal) - 3):
        score = signal[i]
        if score < 4.0 or score < max(signal[i - 2 : i + 3]):
            continue
        near = signal[max(0, i - 13) : i + 14]
        if score > np.median(near) * 2.2 + 1.5 or score > 36:
            if hits and i - hits[-1] < 5 and score > signal[hits[-1]]:
                hits.pop()
            if not hits or i - hits[-1] >= 5:
                hits.append(i)
    b = [0, *hits, len(s)]
    print("Candidate cuts", len(b))
    Path("work/cuts.txt").write_text(" ".join(map(str, b)))
    video = cv2.VideoCapture(str(work / "guide.mp4"))
    frames = []
    pick = {int((a + z - 1) * 0.5): (j, a, z) for j, (a, z) in enumerate(zip(b, b[1:]))}
    for i in range(len(s)):
        video.grab()
        if i in pick:
            j, a, z = pick[i]
            ok, img = video.retrieve()
            frames.append(
                (
                    f"{j}  {a}  {a / 60:.2f}+{(z - a) / 60:.1f}",
                    cv2.resize(img, (214, 120)),
                )
            )
    sheet(frames, "cuts", 208, 6, 8)


def subs():
    masks = np.load(work / "masks.npy")

    def mask(index):
        return np.unpackbits(masks[index]).reshape(46, 640).astype(bool)

    events = []
    for i in range(5, len(masks) - 4, 3):
        m = mask(i) & mask(i + 4) & mask(i - 4)
        if m.sum() < 42 or m.sum() > 2900:
            continue
        if (
            events
            and i - events[-1][1] < 12
            and (m & events[-1][2]).sum() > 0.44 * min(m.sum(), events[-1][2].sum())
        ):
            events[-1][1] = i
        else:
            events.append([i, i, m])
    good = [(a - 4, b + 5) for a, b, m in events if b - a >= 12]
    video = cv2.VideoCapture(str(work / "guide.mp4"))
    frames = []
    indices = {(a + b) // 2: (j, a, b) for j, (a, b) in enumerate(good)}
    for i in range(len(masks)):
        video.grab()
        if i in indices:
            j, a, z = indices[i]
            ok, img = video.retrieve()
            frames.append((f"{j}  {a}-{z}  {a / 60:.2f}", img[313:359]))
    sheet(frames, "subs", 540, 2, 16, True)
    np.savetxt(work / "subs.txt", good, fmt="%d")


if __name__ == "__main__":
    for op in sys.argv[1:]:
        globals()[op]()
