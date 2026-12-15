"""Compare the approved previous gait and proposed v5 with flat ID maps only."""

import importlib.util
import json
from pathlib import Path

import cv2 as cv
import horse
import numpy as np
from storyboard import CORE, NEAR, layer_colors, text

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "analysis/v5"
spec = importlib.util.spec_from_file_location("horse4", ROOT / "source/v4/horse.py")
old = importlib.util.module_from_spec(spec)
spec.loader.exec_module(old)
FRAMES = [30, 75, 103, 158]


def inspect():
    cv.setNumThreads(2)
    OUT.mkdir(parents=True, exist_ok=True)
    board = np.full((1490, 1656, 3), (20, 15, 11), np.uint8)
    text(board, "GALLOP    /    LAYER STUDY", (26, 48), CORE, 0.86)
    text(board, "V4    /    BARREL IN FRONT", (348, 101), CORE, 0.67)
    text(board, "V5    /    NEAR LEGS IN FRONT", (1080, 101), NEAR, 0.67)
    text(board, "HOOF CENTERS   /   CLOSEST PAIR   /   180 FRAMES", (928, 46), (174, 153, 139), 0.66)
    result = {}
    contacts = {}
    for col, rig in enumerate([old, horse]):
        distances = []
        hidden = []
        root_area = []
        for i in range(180):
            joints = {}
            ids, bones = rig.pose(i / 180, joints)
            labels = [name for name, *_ in bones]
            hoof = [k for k in labels if k.endswith("-hoof")]
            pts = np.array([joints[n][1] for n in hoof])
            d = np.linalg.norm(pts[:, None] - pts, axis=2)
            dist = d[np.triu_indices(4, 1)].min()
            distances.append(dist)
            planted = {n for n in hoof if abs(joints[n][1][1] - 933) < 1e-4}
            if col == 0:
                contacts[i] = {n: joints[n][1] for n in planted}
            else:
                assert planted == contacts[i].keys()
                for n in planted:
                    assert np.allclose(contacts[i][n], joints[n][1], rtol=0, atol=1e-4)
                assert (
                    labels.index("far-fore-upper")
                    < labels.index("barrel")
                    < labels.index("neck")
                    < labels.index("near-fore-upper")
                )
            counts = np.bincount(ids.ravel(), minlength=39)
            hidden.append(sum(int(counts[labels.index(n) + 1] < 400) for n in hoof))
            root_area.append(
                sum(int(counts[labels.index(n) + 1]) for n in ["near-hind-upper", "near-fore-upper"])
            )
            if i in FRAMES:
                y = 126 + FRAMES.index(i) * 337
                x = 164 + col * 744
                if not col:
                    text(board, f"F{i:03d}", (25, y + 129), CORE, 0.79)
                    text(board, f"{i / 60:.2f} s", (25, y + 166), (176, 164, 153), 0.57)
                image = layer_colors(bones)[ids]
                cv.line(image, (120, 935), (1800, 935), (97, 90, 81), 2, cv.LINE_AA)
                tile = cv.resize(image[242:982, 150:1770], (716, 327), interpolation=cv.INTER_AREA)
                board[y : y + 327, x : x + 716] = tile
                text(board, f"{dist:.1f} px", (x + 16, y + 34), NEAR if col else CORE, 0.66)
        result[f"v{col + 4}"] = {
            "closest_px": round(float(min(distances)), 3),
            "frame": int(np.argmin(distances)),
            "below_70px_frames": int(np.sum(np.array(distances) < 70)),
            "hooves_below_400_pixels_total": sum(hidden),
            "median_visible_near_upper_px": int(np.median(root_area)),
        }
    assert cv.imwrite(str(OUT / "layers.png"), board)
    print(result)
    (OUT / "layers.json").write_text(json.dumps(result, indent=2), encoding="utf8")


if __name__ == "__main__":
    inspect()
