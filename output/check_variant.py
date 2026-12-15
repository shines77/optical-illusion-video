"""Check motion, framing and loop joins after exporting a v5 camera variant."""

import argparse
import json
import sys
from pathlib import Path

import cv2 as cv
import numpy as np


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("preset", type=Path)
    parser.add_argument("--movie", type=Path)
    args = parser.parse_args()
    preset = args.preset.resolve()
    cfg = json.loads(preset.read_text(encoding="utf-8"))
    project = preset.parents[2]
    version = preset.parent.name
    movie = args.movie or project / f"{project.name}-{version}.mp4"
    sys.path.insert(0, str(project.parent / cfg["base"] / "source" / "v5"))
    import render as r

    cv.setNumThreads(1)
    w, h = cfg["size"]
    camera = cfg.get("square")
    width = camera["side"] if camera else r.W
    travel = r.PERIOD * w / (width * r.FRAMES)
    shift = np.float32([[1, 0, -travel], [0, 1, 0]])
    end = w - int(np.ceil(travel)) - 2
    masks = []
    for i in range(r.STRIDE):
        owners, _ = r.pose(i / r.STRIDE)
        if camera:
            left, top = camera["left"], camera["top_pad"]
            x, _, dx, _ = cv.boundingRect(owners)
            if x <= left or x + dx >= left + width:
                raise ValueError(f"Animal cropped at phase {i}")
            owners = cv.copyMakeBorder(
                owners[:, left:left + width], top, width - r.H - top, 0, 0, cv.BORDER_CONSTANT
            )
        mask = cv.resize(owners, (w, h), interpolation=cv.INTER_NEAREST)
        masks.append(cv.compare(mask, 0, cv.CMP_NE))

    cap = cv.VideoCapture(str(movie))
    if not cap.isOpened() or cap.get(cv.CAP_PROP_FPS) != r.FPS:
        raise ValueError("Check file and frame rate.")
    rows, stats = [], []
    for i in range(r.FRAMES + 1):
        if i < r.FRAMES:
            ok, bgr = cap.read()
            if not ok or bgr.shape != (h, w, 3):
                raise ValueError(f"Missing or invalid frame {i}")
            gray = cv.cvtColor(bgr, cv.COLOR_BGR2GRAY)
        else:
            if cap.read()[0]:
                raise ValueError("Unexpected extra frames.")
            gray = first
        if i == 0:
            first = previous = gray
            continue
        aligned = cv.warpAffine(previous, shift, (w, h), flags=cv.INTER_CUBIC)
        delta = cv.absdiff(aligned[:, :end], gray[:, :end])
        mask = masks[i % r.STRIDE][:, :end]
        inverse = cv.bitwise_not(mask)
        gap = abs(cv.mean(gray[:, :end], mask)[0] - cv.mean(gray[:, :end], inverse)[0])
        stats.append((delta.mean(), cv.mean(delta, mask)[0], cv.mean(delta, inverse)[0], gap))
        if i in (2, 45, 82, 121, 163):
            size = (320, round(320 * h / w))
            still = cv.resize(bgr, size, interpolation=cv.INTER_AREA)
            residual = cv.convertScaleAbs(cv.blur(delta, (9, 9)), alpha=4)
            tile = cv.resize(residual, size, interpolation=cv.INTER_AREA)
            rows.append(np.hstack([still, cv.cvtColor(tile, cv.COLOR_GRAY2BGR)]))
        previous = gray
    cap.release()
    values = np.array(stats)
    joins = values[r.STRIDE - 1::r.STRIDE, 0]
    report = {
        "frames": len(stats),
        "stride_joins_then_wrap": joins.round(3).tolist(),
        "mean_animal_motion": round(values[:, 1].mean(), 3),
        "mean_background_motion": round(values[:, 2].mean(), 3),
        "mean_absolute_luma_gap": round(values[:, 3].mean(), 3),
    }
    dest = project / "analysis" / version
    dest.mkdir(parents=True, exist_ok=True)
    print(movie.name, report)
    (dest / "motion.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    cv.imwrite(str(dest / "motion.jpg"), np.vstack(rows))
    if not np.isclose(joins[-1], np.median(joins[:-1]), rtol=0.12):
        raise ValueError("Loop transition differs from the internal stride joins.")
    if values[:, 1].mean() <= values[:, 2].mean():
        raise ValueError("Insufficient subject motion after background compensation.")


if __name__ == "__main__":
    main()
