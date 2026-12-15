"""Evaluate visibility around the hip, independent of the moving background."""

import argparse
import json
from collections import deque
from pathlib import Path

import cv2 as cv
import dog
import numpy as np
from compare_poses import previous
from reference import OUT, ROOT


def evaluate(path, rig):
    cap = cv.VideoCapture(str(path))
    if not cap.isOpened():
        raise ValueError(path)
    window = deque(maxlen=5)
    rows = []
    gradients = []
    kernel = cv.getStructuringElement(cv.MORPH_ELLIPSE, (17, 17))
    for i in range(180):
        ok, bgr = cap.read()
        assert ok
        gray = cv.cvtColor(bgr, cv.COLOR_BGR2GRAY)
        ids, bones = rig.pose(i / 180)
        names = [n for n, *_ in bones]
        torso = names.index("torso")
        leg = names.index("near-hind-0")
        _, c, r, _ = bones[torso]
        window.append((gray, c, r))
        # Sample both horizontal and vertical pixel neighbors on the still image.
        if i % 5 == 0:
            values = []
            for g, m in [(gray, ids), (gray.T, ids.T)]:
                d = cv.absdiff(g[:, 1:], g[:, :-1])
                a, b = m[:, 1:], m[:, :-1]
                values.append(
                    [
                        d[(a == 0) ^ (b == 0)].mean(),
                        d[(a != b) & (a != 0) & (b != 0)].mean(),
                        d[a == b].mean(),
                    ]
                )
            gradients.append(np.mean(values, axis=0))
        if len(window) < 5:
            continue
        # Compare the near thigh with the torso within 8 px of the shared boundary.
        # The leg moves to opposite sides of a stationary torso point before and
        # after contact. The smaller residual suppresses one-sided disocclusions.
        g, center, rotation = window[2]
        ids = rig.pose((i - 2) / 180)[0]
        x, y = np.rint(center).astype(int)
        x, y = max(x - 575, 0), max(y - 330, 0)
        cut = np.s_[y : y + 660, x : x + 630]
        hip = np.uint8(ids[cut] == leg + 1)
        trunk = np.uint8(ids[cut] == torso + 1)
        inside = hip & cv.dilate(trunk, kernel)
        outside = trunk & cv.dilate(hip, kernel)
        if min(inside.sum(), outside.sum()) < 480:
            continue

        def aligned(item, target=rotation, offset=[x, y] - center, size=g[cut].shape[::-1]):
            old, origin, basis = item
            linear = basis.T @ target
            m = np.column_stack([linear, origin + linear @ offset])
            return cv.warpAffine(old, m, size, flags=cv.INTER_CUBIC | cv.WARP_INVERSE_MAP)

        err = cv.min(cv.absdiff(g[cut], aligned(window[0])), cv.absdiff(g[cut], aligned(window[-1])))
        a = cv.mean(err, mask=inside)[0]
        b = cv.mean(err, mask=outside)[0]
        rows.append([a, b, a - b])
    cap.release()
    return {
        "pair_count": len(rows),
        "median_leg_torso_gap": np.round(np.median(rows, axis=0), 3).tolist(),
        "still_gradient_exterior_interior_same": np.round(np.median(gradients, axis=0), 3).tolist(),
    }


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--trial", type=Path, help="Optional 180-frame alternative trial")
    args = ap.parse_args()
    cv.setNumThreads(2)
    OUT.mkdir(parents=True, exist_ok=True)
    results = {
        "v4": evaluate(ROOT / "vanishing-dog-v4.mp4", previous()),
        "v5": evaluate(ROOT / "vanishing-dog-v5.mp4", dog),
    }
    if args.trial:
        results["trial"] = evaluate(args.trial, dog)
    print(results)
    (OUT / "overlap.json").write_text(json.dumps(results, indent=2), encoding="utf8")
