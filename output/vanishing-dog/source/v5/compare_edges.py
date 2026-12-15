"""Compare outer and overlapping contours on decoded, phase-matched frames."""

import argparse
import json
from pathlib import Path

import cv2 as cv
import dog
import numpy as np
from compare_poses import previous
from edge_audit import inspect
from inspect_edges import torso_residual
from reference import OUT, ROOT, VIDEO

V4 = ROOT / "vanishing-dog-v4.mp4"
V5 = ROOT / "vanishing-dog-v5.mp4"


def residual(last, now, speed):
    n = int(speed)
    f = speed - n
    aligned = cv.addWeighted(last[:, n:-1], 1 - f, last[:, n + 1 :], f, 0)
    return cv.absdiff(now[:, : -n - 1], aligned)


def samples(path, ref, speed):
    cap = cv.VideoCapture(str(path))
    center = 30 if ref else 32
    neighbors = []
    for i in range(center + 4):
        ok, frame = cap.read()
        if not ok:
            raise ValueError(path)
        g = cv.cvtColor(frame[148:924] if ref else frame[:, 120:1800], cv.COLOR_BGR2GRAY)
        if i == 1:
            last = g
        if i == 2:
            leg = residual(last, g, speed)
            still = frame[148:924] if ref else frame[:, 120:1800]
        if i >= center - 3:
            neighbors.append(g)
    cap.release()
    trunk = torso_residual(neighbors)
    scale = g.shape[1] / 1206
    tiles = []
    for image, x, y in [(leg, 790, 295), (trunk, 270, 233), (still, 270, 233)]:
        p = image[round(y * scale) : round((y + 190) * scale), round(x * scale) : round((x + 340) * scale)]
        if p.ndim == 2:
            p = cv.cvtColor(cv.convertScaleAbs(p, alpha=4), cv.COLOR_GRAY2BGR)
        tiles.append(cv.resize(p, (568, 318), interpolation=cv.INTER_LINEAR))
    return tiles


def board(movie, speed, name):
    canvas = np.full((1204, 1776, 3), (28, 20, 14), np.uint8)

    def label(text, x, y, size=0.74, color=(220, 220, 220)):
        cv.putText(canvas, text, (x, y), cv.FONT_HERSHEY_SIMPLEX, size, color, 1, cv.LINE_AA)

    for i, title in enumerate(
        [
            "01    FORELEG   /   BACKGROUND ALIGNED     F002",
            "02    HIND LEG OVER TORSO   /   TORSO ALIGNED     F030   /   F032   /   F032",
            "03    PAUSED   /   HIP DETAIL     F002",
        ]
    ):
        label(title, 20, 95 + 384 * i, 0.69, (183, 165, 148))
    for j, (path, dx, title) in enumerate(
        [(VIDEO, 9, "ORIGINAL"), (V4, 10128 / 900, "V4"), (movie, speed, "V5")]
    ):
        x = 18 + j * 586
        label(title, x, 48, 0.93, (189, 222, 62) if j == 2 else (232, 225, 209))
        for k, im in enumerate(samples(path, j == 0, dx)):
            y = 112 + 384 * k
            canvas[y : y + 318, x : x + 568] = im
    assert cv.imwrite(str(OUT / (name + ".png")), canvas)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("movie", type=Path, nargs="?", default=V5)
    ap.add_argument("--period", type=int, default=9000)
    args = ap.parse_args()
    cv.setNumThreads(2)
    speed = args.period / 900
    name = args.movie.stem + "-edges"
    OUT.mkdir(parents=True, exist_ok=True)
    board(args.movie, speed, name)
    results = {
        "v4": inspect(V4, previous(), 10128 / 900, 180),
        "v5": inspect(args.movie, dog, speed, 180),
    }
    print(results)
    (OUT / (name + ".json")).write_text(json.dumps(results, indent=2), encoding="utf8")


if __name__ == "__main__":
    main()
