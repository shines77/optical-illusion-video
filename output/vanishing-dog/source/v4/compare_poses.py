"""Compare untextured v3/v4 rig silhouettes at the same phase as the recovered original."""

import importlib.util
import json
from pathlib import Path

import cv2 as cv
import dog
import numpy as np
from reference import OUT


def previous():
    path = Path(__file__).resolve().parents[1] / "v3/dog.py"
    spec = importlib.util.spec_from_file_location("dog_v3", path)
    rig = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(rig)
    return rig


def label(canvas, msg, x, y, color=(226, 214, 203), size=0.68):
    cv.putText(canvas, msg, (x, y), cv.FONT_HERSHEY_SIMPLEX, size, color, 1, cv.LINE_AA)


def silhouette(rig, t):
    ids, _ = rig.pose(t)
    return cv.resize((ids[73:1053, 120:1800] > 0).astype("f"), (480, 280), interpolation=cv.INTER_AREA)


def compare():
    cv.setNumThreads(2)
    original = np.load(OUT / "dog-motion.npz")["residual"]
    prior = previous()
    dark = np.array([30, 23, 17])
    accent = (189, 222, 62)
    stages = {
        0: "EXTENSION",
        28: "LANDING",
        56: "LOAD",
        70: "FOLD",
        84: "GATHER",
        113: "PUSH",
        141: "LIFT",
        155: "REACH",
    }
    board = np.full((108 + len(stages) * 298, 1640, 3), (20, 15, 11), np.uint8)
    label(board, "CANINE GALLOP    /    MATCHED PHASES   /   V4 TIME", 22, 39, size=0.9)
    label(board, "MOTION ESTIMATE    /    RIG SILHOUETTES", 1110, 36, (171, 154, 134), 0.63)
    for x, msg, c in [
        (154, "REFERENCE    /    2.81 s", (217, 210, 200)),
        (650, "V3 LOOP    /    3.00 s", (115, 177, 241)),
        (1146, "V4    /    3.00 s", accent),
    ]:
        label(board, msg, x, 83, c, 0.73)
    scores = []
    for i, raw in enumerate(original):
        r = cv.GaussianBlur(raw, (9, 9), 2)[80:360]
        t = i / len(original)
        v3, v4 = silhouette(prior, t), silhouette(dog, t)
        xx, yy = np.meshgrid(np.arange(480), np.arange(280))
        hip = dog.sample(dog.BODY, t * 16)[0]
        regions = [np.ones(r.shape, bool), yy >= 180, xx < (hip - 22) * 2]
        row = []
        for region in regions:
            for v in (v3, v4):
                a = (r > 16) & region
                b = (v > 0.5) & region
                row.append((a & b).sum() / max(1, (a | b).sum()))
        scores.append(row)
        if i not in stages:
            continue
        y = 100 + list(stages.keys()).index(i) * 298
        label(board, stages[i], 16, y + 106, (195, 177, 161), 0.58)
        label(board, f"F{round(t * 180):03d}", 16, y + 145, accent, 0.66)
        label(board, f"{t * 3:.2f} s", 16, y + 176, (165, 145, 125), 0.55)
        for j, (val, col) in enumerate(
            [
                (np.clip((r.astype(float) - 5) / 36, 0, 1), (237, 232, 221)),
                (v3, (131, 170, 215)),
                (v4, (185, 219, 133)),
            ]
        ):
            x = 154 + j * 496
            tile = board[y : y + 280, x : x + 480]
            tile[:] = dark + (np.array(col) - dark) * val[:, :, None]
            cv.line(tile, (14, 260), (466, 260), (88, 74, 62), 1, cv.LINE_AA)
    scores = np.mean(scores, axis=0).reshape(3, 2)
    result = {
        name: {"v3": round(float(x), 4), "v4": round(float(y), 4)}
        for name, (x, y) in zip(["full", "lower_legs_y130_plus", "tail_region"], scores)
    }
    print(result)
    (OUT / "pose-comparison.json").write_text(json.dumps(result, indent=2))
    assert cv.imwrite(str(OUT / "reference-comparison.png"), board)


if __name__ == "__main__":
    compare()
