"""Measure the paw signal at ground contact for two background speeds."""

import cv2 as cv
import numpy as np
from dog import STRIDE, TRACKS, pose
from reference import OUT


def measure(movie, scroll):
    v = cv.VideoCapture(str(OUT / movie))
    ok, prev = v.read()
    prev = cv.cvtColor(prev, cv.COLOR_BGR2GRAY)
    scores = []
    visuals = []
    for i in range(1, STRIDE):
        ok, b = v.read()
        assert ok
        gray = cv.cvtColor(b, cv.COLOR_BGR2GRAY)
        diff = cv.absdiff(prev[:, scroll:], gray[:, :-scroll])
        prev = gray
        labels, parts = pose(i / STRIDE)
        for k, (name, *_) in enumerate(parts, 1):
            if not name.endswith("-3") or name[:-2] not in TRACKS:
                continue
            start, duration, *_ = TRACKS[name[:-2]]
            if not (0.1 < (16 * i / STRIDE - start) % 16 < duration):
                continue
            roi = diff[880:1000]
            mask = labels[880:1000, :-scroll] == k
            if mask.sum() > 250:
                scores.append(roi[mask].mean())
        if i in [31, 60, 121]:
            visuals.append(cv.resize(cv.convertScaleAbs(cv.blur(diff, (13, 13)), alpha=4), (384, 216)))
    v.release()
    print(movie, len(scores), np.round(np.percentile(scores, [10, 50, 90]), 2))
    return np.hstack(visuals)


if __name__ == "__main__":
    cv.setNumThreads(2)
    cv.imwrite(
        str(OUT / "trial-paws.png"), np.vstack([measure("trial.mp4", 12), measure("trial-14.mp4", 14)])
    )
