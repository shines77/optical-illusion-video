"""Compare the untextured animation layers and paw spacing in v3 and v4."""

import json

import cv2 as cv
import dog
import numpy as np
from compare_poses import previous
from reference import OUT
from storyboard import BG, CORE, DARK, FAR, MUTED, NEAR, text

BLUE = (189, 136, 74)
VIOLET = (221, 158, 186)


def layer(name):
    if name.startswith("near"):
        return NEAR
    if name.startswith("far"):
        return FAR
    if name in ("neck", "jaw", "head", "ear"):
        return VIOLET
    if name.startswith("tail"):
        return (115, 99, 84)
    if name == "torso":
        return BLUE
    return {
        "spine-0": (140, 110, 62),
        "spine-1": (191, 147, 77),
        "spine-2": (146, 100, 48),
        "spine-3": (217, 160, 90),
        "pelvis": (235, 194, 115),
        "thorax": (164, 137, 80),
    }[name]


def frame(rig, i):
    j = {}
    mask, parts = rig.pose(i / dog.STRIDE, j)
    colors = np.uint8([DARK] + [layer(b[0]) for b in parts])
    return j, mask, colors


def main():
    cv.setNumThreads(2)
    old = previous()
    raw = np.load(OUT / "dog-motion.npz")["residual"]
    stages = {0: "REACH", 30: "LOAD", 60: "TOE OFF", 75: "TUCK", 90: "GATHER", 102: "PASS", 121: "PUSH"}
    board = np.full((1940, 1560, 3), BG, np.uint8)
    text(board, "TRUNK & PAWS     /     04", (30, 47), CORE, 0.94)
    for j, (title, color) in enumerate([("TRUNK", BLUE), ("NECK", VIOLET), ("LEFT", FAR), ("RIGHT", NEAR)]):
        x = 882 + j * 164
        cv.circle(board, (x, 38), 7, color, -1, cv.LINE_AA)
        text(board, title, (x + 18, 46), color, 0.65)
    for j, title in enumerate(["ORIGINAL   /   MOTION", "V3   /   LAYERS", "V4   /   RIGHT SIDE"]):
        text(board, title, (142 + 470 * j, 100), NEAR if j == 2 else CORE, 0.75)
    distances = [[], []]
    roll = [[], []]
    excess = [[], []]
    miss = [[], []]
    for i in range(180):
        ref = cv.GaussianBlur(raw[round(i * 169 / 180) % 169], (9, 9), 2)
        _x, _y, X, Y = dog.sample(dog.BODY, i * 16 / dog.STRIDE)[:4]
        cx = 120
        visible = i in stages
        if visible:
            top = 120 + list(stages).index(i) * 258
            text(board, f"F{i:03d}", (21, top + 102), NEAR, 0.69)
            text(board, stages[i], (21, top + 134), MUTED, 0.52)
            crop = ref[118:350, 2 * (cx - 110) : 2 * (cx + 110)]
            strength = np.clip((crop.astype(float) - 5) / 36, 0, 1)
            view = np.uint8(np.array(DARK) + strength[:, :, None] * (np.array(CORE) - DARK))
            board[top : top + 240, 142:598] = cv.resize(view, (456, 240))
        for k, rig in enumerate((old, dog)):
            pts, ids, palette = frame(rig, i)
            if visible:
                left = 612 + 470 * k
                crop = ids[206:1018, 120 + 7 * (cx - 110) : 120 + 7 * (cx + 110)]
                tile = board[top : top + 240, left : left + 456]
                tile[:] = cv.resize(palette[crop], (456, 240), interpolation=cv.INTER_AREA)
                cv.line(tile, (0, 230), (455, 230), (100, 88, 70), 1, cv.LINE_AA)
            if 60 <= i <= 108:
                toes = np.array([pts[n + "-3"][1] for n in dog.TRACKS])
                d = np.linalg.norm(toes[:, None] - toes, axis=2)
                distances[k].append(d[np.triu_indices(4, 1)].min())
            for n, (at, duration, *_) in dog.TRACKS.items():
                if (i * 16 / dog.STRIDE - at) % 16 <= duration:
                    heel, toe = pts[n + "-3"]
                    roll[k].append(toe[1] - heel[1])
            # Rear half of the chest, immediately behind the foreleg root.
            l, h = round(2 * X) - 50, round(2 * Y)
            roi = ref[h : h + 50, l : l + 50] > 16
            mask = (
                cv.resize(ids[73:1053, 120:1800], (480, 280), interpolation=cv.INTER_NEAREST)[
                    h - 80 : h - 30, l : l + 50
                ]
                > 0
            )
            excess[k].append(np.mean(mask & ~roi))
            miss[k].append(np.mean(~mask & roi))
    stats = {}
    for k, version in enumerate(["v3", "v4"]):
        stats[version] = {
            "F060_F108_min_projected_toe_spacing_px": round(float(np.min(distances[k])), 2),
            "F060_F108_median_nearest_toe_spacing_px": round(float(np.median(distances[k])), 2),
            "F060_F108_pairs_below_70px_frames": int(np.sum(np.array(distances[k]) < 70)),
            "max_stance_pad_lift_px": round(float(np.max(roll[k])), 2),
            "chest_excess_fraction": round(float(np.mean(excess[k])), 4),
            "chest_missing_fraction": round(float(np.mean(miss[k])), 4),
        }
    print(stats)
    (OUT / "details.json").write_text(json.dumps(stats, indent=2), encoding="utf-8")
    assert cv.imwrite(str(OUT / "layers.png"), board)


if __name__ == "__main__":
    main()
