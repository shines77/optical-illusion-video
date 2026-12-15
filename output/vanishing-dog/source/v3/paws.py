"""Measure motion over visible paw regions after aligning the decoded background."""

import argparse
import json
from pathlib import Path

import cv2 as cv
import dog
import numpy as np
from compare_poses import previous
from reference import OUT, ROOT, VIDEO

V2 = ROOT / "vanishing-dog-v2.mp4"
V3 = ROOT / "vanishing-dog-v3.mp4"
KEYS = [20, 34, 54, 70, 84, 96, 112, 124]


def measure(path, rig):
    ref = rig is None
    speed = 9 if ref else 12
    cap = cv.VideoCapture(str(path))
    assert cap.isOpened()
    samples = {
        k: [] for k in ["stance", "fore", "hind", "midstance", "gather", "gather_weakest", "pause_gap", "sky"]
    }
    tiles = []
    for i in range(169):
        ok, frame = cap.read()
        assert ok
        g = cv.cvtColor(frame, cv.COLOR_BGR2GRAY)
        if i == 0:
            prev = g
            continue
        diff = cv.absdiff(prev[:, speed:], g[:, :-speed])
        prev = g
        samples["sky"].append(diff[:50].mean())
        if i in KEYS:
            # 240-unit stage. Keep the same scale and crop at all phases.
            left = 36 if i < 70 else 20
            x = round(left * 1206 / 240) if ref else left * 7 + 120
            crop = diff[559:895, x : x + 995] if ref else diff[572:1041, x : x + 1386]
            tiles.append(
                cv.resize(
                    cv.convertScaleAbs(cv.blur(crop, (9, 9) if ref else (13, 13)), alpha=5),
                    (450, 152),
                    interpolation=cv.INTER_AREA,
                )
            )
        if ref:
            continue
        labels, parts = rig.pose(i / dog.STRIDE)
        if i % 4 == 0:
            mask = np.uint8(labels > 0)
            samples["pause_gap"].append(abs(cv.mean(g, mask)[0] - cv.mean(g, 1 - mask)[0]))
        gathered = []
        for k, (name, center, *_) in enumerate(parts, 1):
            if name[:-2] not in dog.TRACKS or not name.endswith("-3"):
                continue
            start, duration, *_ = rig.TRACKS[name[:-2]]
            t = (16 * i / dog.STRIDE - start) % 16
            stance = 0.12 < t < duration
            x, y = np.rint(center).astype(int)
            roi = np.s_[
                max(y - 78, 880 if stance else 0) : min(y + 78, 1000 if stance else 1080), x - 78 : x + 78
            ]
            owner = labels[roi] == k
            if owner.sum() <= 250:
                continue
            score = diff[roi][owner].mean()
            if stance:
                samples["stance"].append(score)
                samples["fore" if "fore" in name else "hind"].append(score)
                if 0.33 < t / duration < 0.61:
                    samples["midstance"].append(score)
            if 56 <= i <= 101 and not stance:
                samples["gather"].append(score)
                gathered.append(score)
        if gathered:
            samples["gather_weakest"].append(min(gathered))
    cap.release()
    return {
        k: {"n": len(v), "median": round(float(np.median(v)), 3), "mean": round(float(np.mean(v)), 3)}
        for k, v in samples.items()
        if v
    }, tiles


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("movie", type=Path, nargs="?", default=V3)
    args = parser.parse_args()
    cv.setNumThreads(2)
    board = np.full((1400, 1488, 3), (28, 20, 14), np.uint8)
    metrics = {}
    for j, (path, rig, title) in enumerate(
        [(VIDEO, None, "ORIGINAL"), (V2, previous(), "V2"), (args.movie, dog, "V3")]
    ):
        scores, tiles = measure(path, rig)
        metrics[path.name] = scores
        x = 90 + j * 464
        cv.putText(
            board,
            title,
            (x, 52),
            cv.FONT_HERSHEY_SIMPLEX,
            0.92,
            (181, 225, 89) if j == 2 else (221, 214, 200),
            2,
            cv.LINE_AA,
        )
        for i, (f, tile) in enumerate(zip(KEYS, tiles)):
            y = 78 + 164 * i
            if j == 0:
                cv.putText(
                    board,
                    f"F{f:03}",
                    (11, y + 82),
                    cv.FONT_HERSHEY_SIMPLEX,
                    0.66,
                    (201, 186, 166),
                    1,
                    cv.LINE_AA,
                )
            board[y : y + 152, x : x + 450] = cv.cvtColor(tile, cv.COLOR_GRAY2BGR)
    base = OUT / (args.movie.stem + "-paws")
    assert cv.imwrite(str(base.with_suffix(".png")), board)
    base.with_suffix(".json").write_text(json.dumps(metrics, indent=2), encoding="utf-8")
    print(metrics)


if __name__ == "__main__":
    main()
