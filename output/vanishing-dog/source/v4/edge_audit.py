"""Measure inner and outer boundary bands in the decoded v3 loop. No v4 render."""

import json

import cv2 as cv
import numpy as np
from compare_poses import previous
from reference import OUT, ROOT


def inspect(path, rig, speed, stride):
    cap = cv.VideoCapture(str(path))
    assert cap.isOpened()
    samples = {k: [] for k in ("stance", "swing", "gather")}
    last = None
    for i in range(stride):
        ok, bgr = cap.read()
        assert ok
        gray = cv.cvtColor(bgr, cv.COLOR_BGR2GRAY)
        if last is not None:
            lo = int(speed)
            d = speed - lo
            compensated = cv.addWeighted(last[:, lo:-1], 1 - d, last[:, lo + 1 :], d, 0)
            diff = cv.absdiff(compensated, gray[:, : -lo - 1])
            ids, parts = rig.pose(i / stride)
            for k, (name, c, *_) in enumerate(parts, 1):
                if name[:-2] not in rig.TRACKS or not name.endswith("-3"):
                    continue
                start, length, *_ = rig.TRACKS[name[:-2]]
                u = ((16 * i / stride - start) % 16) / length
                if 0.18 < u < 0.82:
                    state = "stance"
                elif 60 <= i <= 108 and u > 1:
                    state = "gather"
                elif u > 1 and (i < 10 or i > 149):
                    state = "swing"
                else:
                    continue
                x, y = np.round(c).astype(int)
                roi = np.s_[y - 94 : y + 94, x - 94 : x + 94]
                owner = ids[roi]
                paw = np.uint8(owner == k)
                bg = np.uint8(owner == 0)
                kernel = cv.getStructuringElement(cv.MORPH_ELLIPSE, (31, 31))
                inner = (paw & cv.dilate(bg, kernel)) > 0
                outer = (bg & cv.dilate(paw, kernel)) > 0
                if min(inner.sum(), outer.sum()) < 320:
                    continue
                data = diff[roi]
                inside = data[inner].mean()
                outside = data[outer].mean()
                samples[state].append([inside, outside, inside - outside])
        last = gray
    cap.release()
    return {
        k: {"samples": len(vals), "median_in_out_gap": np.round(np.median(vals, axis=0), 3).tolist()}
        for k, vals in samples.items()
    }


if __name__ == "__main__":
    cv.setNumThreads(2)
    results = inspect(ROOT / "vanishing-dog-v3-loop.mp4", previous(), 12 * 168.8 / 180, 180)
    print(results)
    (OUT / "v3-edge.json").write_text(json.dumps(results, indent=2), encoding="utf-8")
