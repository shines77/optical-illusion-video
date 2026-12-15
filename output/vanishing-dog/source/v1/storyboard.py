"""Plot the animated rig and compare poses to the aligned motion in the source clip."""

import json

import cv2 as cv
import numpy as np
from dog import GROUND, OFFSET, SCALE, SCROLL, STEP, STRIDE, TRACKS, pose
from reference import OUT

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


def panel(frame):
    joints = {}
    labels, _ = pose(frame / STRIDE, joints)
    tile = np.full((1080, 1920, 3), DARK, np.uint8)
    tile[labels != 0] = [76, 63, 50]
    cv.line(tile, (85, FLOOR), (1835, FLOOR), (90, 84, 72), 3, cv.LINE_AA)
    bone(tile, joints["spine-0"][0], joints["tail-0"][0], CORE, True)
    for name, (p, q) in joints.items():
        if name in ("jaw", "thorax"):
            continue
        color = NEAR if name.startswith("near") else FAR if name.startswith("far") else CORE
        if name == "ear":
            bone(tile, joints["neck"][1], p, CORE, True)
        bone(tile, p, q, color, name.startswith(("tail", "ear")))
    tile = cv.resize(tile, (568, 320), interpolation=cv.INTER_AREA)
    text(tile, f"F{frame:03d}", (22, 34), CORE, 0.62)
    text(tile, f"{frame / FPS:.2f} s", (22, 57), MUTED, 0.51)
    return tile


def storyboard():
    board = np.full((1420, 1776, 3), BG, np.uint8)
    text(board, "CANINE GALLOP    /    01", (24, 53), CORE, 1.0)
    text(board, "ONE STRIDE    /    3.00 s    /    12 POSES", (504, 51), MUTED, 0.64)
    for x, color, label in [(1160, NEAR, "NEAR"), (1345, FAR, "FAR"), (1500, CORE, "SPINE + TAIL")]:
        cv.circle(board, (x, 44), 7, color, -1, cv.LINE_AA)
        text(board, label, (x + 22, 51), color, 0.64)
    for i in range(12):
        x = 20 + (i % 3) * 584
        y = 84 + (i // 3) * 333
        board[y : y + 320, x : x + 568] = panel(round(i * STRIDE / 12))
    assert cv.imwrite(str(OUT / "rig-board.png"), board)


def comparison():
    motion = np.load(OUT / "dog-motion.npz")["residual"]
    stages = [(0, "EXTEND"), (30, "LAND"), (55, "LOAD"), (90, "GATHER"), (120, "DRIVE"), (150, "LIFT")]
    board = np.full((88 + 6 * 296, 1148, 3), BG, np.uint8)
    text(board, "PHASE", (26, 55), MUTED, 0.6)
    text(board, "REFERENCE   /   MOTION ESTIMATE", (146, 55), CORE, 0.68)
    text(board, "DOG  01   /   RIG SILHOUETTE", (660, 55), NEAR, 0.68)
    for i, (frame, title) in enumerate(stages):
        y = 80 + i * 296
        text(board, f"F{frame:03d}", (22, y + 129), CORE, 0.71)
        text(board, title, (22, y + 159), MUTED, 0.52)
        k = round(len(motion) * frame / STRIDE)
        gray = cv.GaussianBlur(motion[k], (7, 7), 1.7)[80:360]
        strength = np.clip((gray.astype(float) - 4) / 37, 0, 1)
        m, _ = pose(frame / STRIDE)
        mask = cv.resize(
            (m[73:1053, 120:1800] > 0).astype(np.float32), (480, 280), interpolation=cv.INTER_AREA
        )
        for x, a, c in [(142, strength, CORE), (642, mask, (208, 200, 176))]:
            tile = board[y : y + 280, x : x + 480]
            tile[:] = DARK + (np.array(c) - DARK) * a[:, :, None]
            cv.line(tile, (11, 260), (469, 260), (91, 80, 65), 1, cv.LINE_AA)
    assert cv.imwrite(str(OUT / "reference-comparison.png"), board)


def audit():
    frames = []
    boundaries = []
    for i in range(STRIDE):
        j = {}
        labels, _ = pose(i / STRIDE, j)
        frames.append(j)
        x, y, w, h = cv.boundingRect(labels)
        boundaries.append([x, y, 1920 - x - w, 1080 - y - h])
        assert y + h - 1 <= FLOOR
    assert np.min(boundaries) > 0
    first, last = {}, {}
    assert np.array_equal(pose(0, first)[0], pose(1, last)[0])
    report = {
        "frames": STRIDE,
        "min_margins_px": np.min(boundaries, axis=0).tolist(),
        "seam_identical": True,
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
            delta = np.abs((heading - np.roll(heading, 1) + 180) % 360 - 180)
            stats[i] = {
                "length_px": round(float(length[0]), 2),
                "max_degrees_per_frame": round(float(delta.max()), 3),
            }
        t = (np.arange(STRIDE) * 16 / STRIDE - touch) % 16
        contact = t <= duration
        toes = seg[contact, 1]
        expected = (
            np.stack([x0 - STEP * t[contact], np.full(contact.sum(), GROUND - 5)], axis=1) * SCALE + OFFSET
        )
        error = np.abs(toes - expected).max()
        assert error < 1e-6 and np.allclose(np.diff(toes[:, 0]), -SCROLL)
        report["limbs"][name] = {
            "bones": stats,
            "contact_frames": np.flatnonzero(contact)[[0, -1]].tolist(),
            "contact_speed_px": -SCROLL,
            "max_contact_error_px": round(float(error), 6),
        }
    (OUT / "rig-check.json").write_text(json.dumps(report, indent=2))


if __name__ == "__main__":
    cv.setNumThreads(3)
    storyboard()
    comparison()
    audit()
