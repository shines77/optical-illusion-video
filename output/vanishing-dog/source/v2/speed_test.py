"""Compare stance motion and background stability after compensating field speed."""

import json

import cv2 as cv
import numpy as np
from dog import STRIDE, TRACKS, pose
from reference import OUT, VIDEO
from render_flat import SCROLL


def residual(prev, g, speed):
    left = round(speed)
    frac = speed - left
    width = g.shape[1] - left - 2
    if abs(frac) > 0.0001:
        shifted = cv.warpAffine(
            prev, np.float32([[1, 0, -speed], [0, 1, 0]]), (width, len(g)), flags=cv.INTER_CUBIC
        )
    else:
        shifted = prev[:, left : left + width]
    return cv.absdiff(shifted, g[:, :width])


def measure(path, speed, ref=False):
    v = cv.VideoCapture(str(path))
    ok, f = v.read()
    prev = cv.cvtColor(f, cv.COLOR_BGR2GRAY)
    samples = []
    backgrounds = []
    visuals = []
    for i in range(1, 169):
        ok, b = v.read()
        assert ok
        gray = cv.cvtColor(b, cv.COLOR_BGR2GRAY)
        diff = residual(prev, gray, speed)
        backgrounds.append(diff[:65].mean())
        prev = gray
        if not ref:
            labels, parts = pose(i / STRIDE)
            for k, (name, *_) in enumerate(parts, 1):
                if not name.endswith("-3") or name[:-2] not in TRACKS:
                    continue
                start, duration, *_ = TRACKS[name[:-2]]
                if not (0.12 < (16 * i / STRIDE - start) % 16 < duration):
                    continue
                mask = labels[880:1000, : diff.shape[1]] == k
                if mask.sum() > 250:
                    samples.append(float(diff[880:1000][mask].mean()))
        if i in [19, 34, 51, 107, 128]:
            crop = diff[603:905, :] if ref else diff[633:1053, 120:1800]
            visuals.append(
                cv.resize(
                    cv.convertScaleAbs(cv.blur(crop, (9, 9) if ref else (13, 13)), alpha=5),
                    (340, 85),
                    interpolation=cv.INTER_AREA,
                )
            )
    v.release()
    data = {"file": path.name, "speed": speed, "sky": float(np.median(backgrounds))}
    if samples:
        data["paw"] = float(np.median(samples))
        data["samples"] = len(samples)
    return data, np.hstack(visuals)


def main():
    cv.setNumThreads(2)
    results = [
        measure(VIDEO, 9, True),
        measure(OUT / "trial-reference.mp4", SCROLL),
        measure(OUT / "trial-12.mp4", 12),
    ]
    stats = json.dumps([part[0] for part in results], indent=2)
    print(stats)
    (OUT / "speed-comparison.json").write_text(stats)
    cv.imwrite(str(OUT / "speed-comparison.png"), np.vstack([part[1] for part in results]))


if __name__ == "__main__":
    main()
