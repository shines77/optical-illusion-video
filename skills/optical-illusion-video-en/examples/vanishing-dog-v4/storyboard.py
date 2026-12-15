"""Plot and audit the 15-second running dog v4 rig without generating textures."""

import argparse
import json
from pathlib import Path

import cv2 as cv
import numpy as np
from dog import (
    CYCLES,
    FRAMES,
    GROUND,
    OFFSET,
    SCALE,
    SCROLL,
    STEP,
    STRIDE,
    TRACKS,
    pose,
)

OUT = Path("output/vanishing-dog/analysis/v4")

NEAR = (189, 222, 62)
FAR = (72, 154, 255)
CORE = (241, 234, 217)
DARK = (30, 23, 17)
MUTED = (174, 153, 133)
BG = (20, 15, 11)
FLOOR = round(GROUND * SCALE + OFFSET[1])
FPS = 60


def text(img, value, point, color=CORE, scale=0.7):
    cv.putText(img, value, point, cv.FONT_HERSHEY_SIMPLEX, scale, color, 1, cv.LINE_AA)


def bone(tile, p, q, color, thin=False):
    start, end = tuple(np.rint(p).astype(int)), tuple(np.rint(q).astype(int))
    cv.line(tile, start, end, DARK, 14 if thin else 18, cv.LINE_AA)
    cv.line(tile, start, end, color, 6 if thin else 9, cv.LINE_AA)
    for xy in [start, end]:
        cv.circle(tile, xy, 10 if thin else 15, color, -1, cv.LINE_AA)
        cv.circle(tile, xy, 5 if thin else 7, DARK, -1, cv.LINE_AA)


def panel(frame, extend=True):
    joints = {}
    labels, _ = pose(frame / STRIDE, joints, extend=extend)
    tile = np.full((1080, 1920, 3), DARK, np.uint8)
    # Bone lines show hidden joints. The fill shows only the visible owner.
    colors = [DARK]
    for name in joints:
        if name.startswith("near"):
            colors.append((92, 102, 34))
        elif name.startswith("far"):
            colors.append((40, 73, 120))
        elif name == "torso":
            colors.append((117, 87, 55))
        elif name.startswith("tail"):
            colors.append((76, 63, 50))
        else:
            colors.append((117, 70, 93))
    tile[:] = np.uint8(colors)[labels]
    bone(tile, joints["torso"][1], joints["neck"][0], CORE, True)
    cv.line(tile, (85, FLOOR), (1835, FLOOR), (90, 84, 72), 3, cv.LINE_AA)
    bone(tile, joints["torso"][0], joints["tail-0"][0], CORE, True)
    bone(tile, joints["torso"][0], joints["near-hind-0"][0], CORE)
    for side in ("near", "far"):
        shoulder = joints[side + "-fore-0"][0]
        origin = joints["neck"][0]
        if np.linalg.norm(shoulder - origin) > 10:
            bone(tile, origin, shoulder, CORE, True)
    for name, (p, q) in joints.items():
        if name in ("jaw", "thorax", "pelvis"):
            continue
        color = NEAR if name.startswith("near") else FAR if name.startswith("far") else CORE
        if name == "ear":
            bone(tile, joints["neck"][1], p, CORE, True)
        bone(tile, p, q, color, name.startswith(("tail", "ear")))
        if name.endswith("-3") and abs(q[1] - FLOOR + 35) < 0.001:
            x = round(q[0])
            cv.line(tile, (x - 35, FLOOR + 3), (x + 35, FLOOR + 3), color, 8, cv.LINE_AA)
    picture = cv.resize(tile, (568, 320), interpolation=cv.INTER_AREA)
    tile = np.full((360, 568, 3), DARK, np.uint8)
    tile[40:] = picture
    cv.line(tile, (21, 44), (547, 44), (53, 45, 35), 1, cv.LINE_AA)
    cv.line(tile, (21, 44), (21 + round(526 * frame / STRIDE), 44), NEAR, 2, cv.LINE_AA)
    text(tile, f"F{frame:03d}", (22, 29), CORE, 0.62)
    text(tile, f"{frame / FPS:.2f} s", (478, 29), MUTED, 0.51)
    return tile


def storyboard(folder):
    board = np.full((1580, 1776, 3), BG, np.uint8)
    text(board, "CANINE GALLOP    /    04", (24, 53), CORE, 1.0)
    text(board, "3.00 s    /    5 STRIDES    /    15 s LOOP", (504, 51), MUTED, 0.64)
    for x, color, label in [(1070, NEAR, "RIGHT / NEAR"), (1330, FAR, "LEFT / FAR"), (1560, CORE, "AXIS")]:
        cv.circle(board, (x, 44), 7, color, -1, cv.LINE_AA)
        text(board, label, (x + 22, 51), color, 0.64)
    for i in range(12):
        x = 20 + (i % 3) * 584
        y = 84 + (i // 3) * 373
        board[y : y + 360, x : x + 568] = panel(round(i * STRIDE / 12))
    assert cv.imwrite(str(folder / "rig-board.png"), board)


def audit(folder):
    frames = []
    assert len(TRACKS) == 4
    names = None
    boundaries = []
    for i in range(FRAMES):
        j = {}
        labels, parts = pose(i / STRIDE, j)
        current = [part[0] for part in parts]
        if names is None:
            names = current
        # The painter assigns increasing IDs. Check both legs at every overlap.
        torso = current.index("torso")
        for side in ("hind", "fore"):
            for segment in range(4):
                far = current.index(f"far-{side}-{segment}")
                near = current.index(f"near-{side}-{segment}")
                for part in ("neck", "head", "ear", "jaw"):
                    assert far < torso < current.index(part) < near
        assert names == current and len(set(current)) == len(current)
        assert np.allclose(np.array([b[2] @ b[2].T for b in parts]), np.eye(2))
        assert cv.connectedComponents((labels != 0).astype(np.uint8))[0] == 2
        frames.append(j)
        x, y, w, h = cv.boundingRect(labels)
        boundaries.append([x, y, 1920 - x - w, 1080 - y - h])
        assert y + h - 1 <= FLOOR
    assert np.min(boundaries) > 0
    first, last = {}, {}
    assert np.array_equal(pose(0, first)[0], pose(1, last)[0])
    assert FRAMES == 900 and FRAMES % STRIDE == 0
    assert all(np.array_equal(first[n], last[n]) for n in first)
    assert np.allclose([j for j in frames[0].values()], [j for j in frames[STRIDE].values()])
    report = {
        "frames": FRAMES,
        "stride_frames": STRIDE,
        "cycles": CYCLES,
        "rig_closes": True,
        "video_verified": False,
        "front_to_back": ["right legs", "head and neck", "torso", "left legs", "tail"],
        "min_margins_px": np.min(boundaries, axis=0).tolist(),
        "pose_cycle_identical": True,
        "limbs": {},
    }
    for name, (touch, duration, x0, _) in TRACKS.items():
        stats = {}
        for i in range(4):
            seg = np.array([f[f"{name}-{i}"] for f in frames])
            d = seg[:, 1] - seg[:, 0]
            length = np.linalg.norm(d, axis=1)
            assert np.ptp(length) < 1e-6
            heading = np.degrees(np.arctan2(d[:, 1], d[:, 0]))
            delta = np.abs((np.diff(heading, append=heading[0]) + 180) % 360 - 180)
            stats[i] = {
                "length_px": round(float(length[0]), 2),
                "max_degrees_per_frame": round(float(delta.max()), 3),
            }
        t = (np.arange(FRAMES) * 16 / STRIDE - touch) % 16
        contact = t <= duration
        toes = seg[contact, 1]
        expected = (
            np.stack([x0 - STEP * t[contact], np.full(contact.sum(), GROUND - 5)], axis=1) * SCALE + OFFSET
        )
        error = np.abs(toes - expected).max()
        assert error < 1e-6 and np.allclose(
            np.diff(toes[:, 0])[np.diff(np.flatnonzero(contact)) == 1], -SCROLL
        )
        report["limbs"][name] = {
            "bones": stats,
            "first_stance": np.flatnonzero(contact[:STRIDE])[[0, -1]].tolist(),
            "contact_speed_px": -SCROLL,
            "max_contact_error_px": round(float(error), 6),
        }
    (folder / "rig-check.json").write_text(json.dumps(report, indent=2))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out", type=Path, default=OUT)
    folder = ap.parse_args().out
    folder.mkdir(parents=True, exist_ok=True)
    cv.setNumThreads(2)
    audit(folder)
    storyboard(folder)
