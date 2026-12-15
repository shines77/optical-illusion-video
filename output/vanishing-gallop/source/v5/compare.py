"""Synchronize v4 and v5, with background-compensated motion below each frame."""

import json
import subprocess

import cv2 as cv
import numpy as np
from compare_layers import OUT, ROOT, horse, old
from storyboard import CORE, NEAR, text

TARGET = OUT / "v4-v5.mp4"


def inspect(gray, diff, rig, frame):
    ids, bones = rig.pose(frame / 180)
    fg = cv.compare(ids, 0, cv.CMP_NE)
    gap = abs(cv.mean(gray, fg)[0] - cv.mean(gray, cv.bitwise_not(fg))[0])
    pred = cv.compare(cv.blur(diff, (21, 21)), 16, cv.CMP_GT)
    truth = fg[:, :-14]
    iou = cv.countNonZero(pred & truth) / cv.countNonZero(pred | truth)
    # Compare gray steps between adjacent pixels across and away from seams.
    sums = np.zeros((3, 2))
    for a, b in [(np.s_[1:, :], np.s_[:-1, :]), (np.s_[:, 1:], np.s_[:, :-1])]:
        delta = cv.absdiff(gray[a], gray[b])
        outer = cv.bitwise_xor(fg[a], fg[b])
        both = cv.bitwise_and(fg[a], fg[b])
        inner = cv.compare(ids[a], ids[b], cv.CMP_NE) & both
        for j, m in enumerate((outer, inner, both ^ inner)):
            n = cv.countNonZero(m)
            sums[j] += (cv.mean(delta, m)[0] * n, n)
    planted = []
    for k, (name, origin, *_) in enumerate(bones, 1):
        hind = "hind" in name
        phase = (frame * 16 / 180 - (9 if hind else 0) - (2.2 if "near" in name else 0)) % 16
        if not name.endswith("-hoof") or phase > (3.75 if hind else 3.45):
            continue
        assert abs(origin[1] - 933) < 1e-4
        x = round(origin[0])
        area = np.s_[880:935, x - 55 : x + 55]
        mask = cv.compare(ids[area], k, cv.CMP_EQ)
        if cv.countNonZero(mask):
            planted.append(cv.mean(diff[area], mask)[0])
    return [iou, gap, *(sums[:, 0] / sums[:, 1])], planted


def main():
    cv.setNumThreads(2)
    if TARGET.exists():
        raise FileExistsError(TARGET)
    caps = [cv.VideoCapture(str(ROOT / f"vanishing-gallop-v{v}.mp4")) for v in (4, 5)]
    last = []
    for cap in caps:
        assert cap.get(cv.CAP_PROP_FRAME_COUNT) == 900 and cap.get(cv.CAP_PROP_FPS) == 60
        cap.set(cv.CAP_PROP_POS_FRAMES, 899)
        last.append(cv.cvtColor(cap.read()[1], cv.COLOR_BGR2GRAY))
        cap.set(cv.CAP_PROP_POS_FRAMES, 0)
    canvas = np.full((1200, 1920, 3), (25, 19, 15), np.uint8)
    metrics = [[], []]
    support = [[], []]
    for j, label in enumerate(("04    /    ORIGINAL STROKES", "05    /    LAYERED CHISEL STROKES")):
        text(canvas, label, (j * 960 + 26, 39), (CORE, NEAR)[j], 0.82)
        text(
            canvas, "MOTION    /    BACKGROUND ALIGNED     -14 PX", (j * 960 + 26, 638), (CORE, NEAR)[j], 0.68
        )
    command = [
        "ffmpeg",
        "-v",
        "error",
        "-n",
        "-f",
        "rawvideo",
        "-pix_fmt",
        "bgr24",
        "-s",
        "1920x1200",
        "-r",
        "60",
        "-i",
        "-",
        "-an",
        "-vf",
        "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p",
        "-c:v",
        "libx264",
        "-threads",
        "6",
        "-preset",
        "fast",
        "-crf",
        "16",
        "-movflags",
        "+faststart",
        str(TARGET),
    ]
    with subprocess.Popen(command, stdin=subprocess.PIPE) as process:
        for i in range(900):
            for j, cap in enumerate(caps):
                ok, image = cap.read()
                assert ok
                gray = cv.cvtColor(image, cv.COLOR_BGR2GRAY)
                diff = cv.absdiff(last[j][:, 14:], gray[:, :-14])
                last[j] = gray
                x = 960 * j
                canvas[60:600, x : x + 960] = cv.resize(image, (960, 540), interpolation=cv.INTER_AREA)
                motion = cv.convertScaleAbs(cv.blur(diff, (9, 9)), alpha=4)
                canvas[660:, x : x + 960] = cv.resize(
                    cv.copyMakeBorder(motion, 0, 0, 0, 14, cv.BORDER_CONSTANT),
                    (960, 540),
                    interpolation=cv.INTER_AREA,
                )[:, :, None]
                if i < 180:
                    row, samples = inspect(gray, diff, (old, horse)[j], i)
                    metrics[j].append(row)
                    support[j].extend(samples)
            canvas[:60, 1690:] = (25, 19, 15)
            text(canvas, f"PHASE   {i % 180:03d}", (1730, 38), CORE, 0.65)
            if i in (30, 75, 103, 158):
                cv.imwrite(str(OUT / f"compare-{i:03d}.png"), canvas)
            process.stdin.write(canvas)
    if process.returncode:
        raise RuntimeError("Comparison encode failed")
    for cap in caps:
        cap.release()
    keys = ["iou", "abs_gray_gap", "outer_step", "inner_step", "inside_step"]
    result = {}
    for j in range(2):
        result[f"v{j + 4}"] = dict(
            zip(keys, np.mean(metrics[j], axis=0).round(4).tolist(), strict=True),
            planted_diff=round(float(np.mean(support[j])), 4),
            planted_samples=len(support[j]),
        )
    report = json.dumps(result, indent=2)
    print(report)
    (OUT / "comparison.json").write_text(report, encoding="utf8")


if __name__ == "__main__":
    main()
