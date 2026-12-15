"""Inspect elbow extension in the flight and landing window, with the earlier v2 as control."""

import json

import cv2 as cv
import numpy as np
from dog import STRIDE, pose
from reference import OUT
from storyboard import BG, CORE, DARK, FAR, MUTED, NEAR, bone, text

# Same world-space crop for the measured residual, original v2 and adjusted v2.
X0, Y0, X1, Y1 = 123, 61, 239, 176
WIDTH, HEIGHT = (X1 - X0) * 4, (Y1 - Y0) * 4
FRAMES = [(141, "REACH"), (155, "FLIGHT"), (0, "EXTEND"), (14, "CONTACT"), (34, "LOAD")]


def joint_angle(joints, side):
    a, b = joints[side + "-fore-0"]
    _, c = joints[side + "-fore-1"]
    u, v = a - b, c - b
    return float(np.rad2deg(np.arccos(np.clip(u @ v / (np.linalg.norm(u) * np.linalg.norm(v)), -1.0, 1.0))))


def panel(f, natural):
    j = {}
    labels, _ = pose(f / STRIDE, j, natural=natural)
    tile = np.full((*labels.shape, 3), DARK, np.uint8)
    tile[labels != 0] = (76, 63, 50)
    cv.line(tile, (350, 983), (1835, 983), (90, 84, 72), 2, cv.LINE_AA)
    for side, color in [("far", FAR), ("near", NEAR)]:
        for i in range(4):
            p, q = j[f"{side}-fore-{i}"]
            bone(tile, p, q, color, True)
    crop = tile[Y0 * 7 - 207 : Y1 * 7 - 207, X0 * 7 + 120 : X1 * 7 + 120]
    return cv.resize(crop, (WIDTH, HEIGHT), interpolation=cv.INTER_AREA), [
        joint_angle(j, s) for s in ("near", "far")
    ]


def main():
    cv.setNumThreads(2)
    r = np.load(OUT / "dog-motion.npz")["residual"]
    # Show the reach and touchdown in chronological order across the phase wrap.
    h = HEIGHT + 58
    board = np.full((132 + len(FRAMES) * h, 1596, 3), BG, np.uint8)
    text(board, "FORELEG EXTENSION     /     02", (22, 46), CORE, 1.0)
    text(board, "NEAR", (1050, 44), NEAR, 0.65)
    text(board, "FAR", (1154, 44), FAR, 0.65)
    text(board, "ELBOW ANGLE  /  DEG", (1255, 44), MUTED, 0.65)
    for i, title in enumerate(["REFERENCE   /   MOTION", "V2   /   STRAIGHT", "V2   /   SOFT REACH"]):
        text(board, title, (144 + 478 * i, 98), NEAR if i == 2 else CORE, 0.71)
    stats = {}
    for row, (f, phase) in enumerate(FRAMES):
        y = 118 + row * h
        text(board, phase, (15, y + HEIGHT // 2 - 7), MUTED, 0.57)
        text(board, f"F{f:03d}", (15, y + HEIGHT // 2 + 26), CORE, 0.68)
        gray = cv.GaussianBlur(r[round(f * len(r) / STRIDE)], (7, 7), 1.7)
        gray = gray[Y0 * 2 : Y1 * 2, X0 * 2 : X1 * 2]
        g = cv.resize(gray, (WIDTH, HEIGHT), interpolation=cv.INTER_CUBIC)
        view = np.clip((g.astype("f") - 5) / 36, 0, 1)
        board[y : y + HEIGHT, 144 : 144 + WIDTH] = np.array(DARK) + (np.array(CORE) - DARK) * view[..., None]
        stats[f] = {}
        for i, mode in enumerate(["before", "after"]):
            x = 144 + 478 * (i + 1)
            tile, angles = panel(f, bool(i))
            board[y : y + HEIGHT, x : x + WIDTH] = tile
            stats[f][mode] = dict(zip(["near", "far"], np.round(angles, 2).tolist()))
            for k, (a, c) in enumerate(zip(angles, [NEAR, FAR])):
                text(
                    board,
                    ("NEAR" if k == 0 else "FAR") + f"  {a:.1f}",
                    (x + 13 + 226 * k, y + HEIGHT + 31),
                    c,
                    0.67,
                )
    for f in [155, 0]:
        assert all(145 < a < 173 for a in stats[f]["after"].values())
    (OUT / "extension.json").write_text(json.dumps(stats, indent=2))
    assert cv.imwrite(str(OUT / "foreleg-comparison.png"), board)
    detail = np.vstack([board[:118], board[118 + h : 118 + 4 * h]])
    assert cv.imwrite(str(OUT / "foreleg-detail.png"), detail)
    print(stats)


if __name__ == "__main__":
    main()
