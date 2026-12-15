"""Inspect decoded original/v3 boundaries and audit v3 strokes before color compositing."""

import json
import sys
from pathlib import Path

import cv2 as cv
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "analysis/v4"
ORIGINAL = ROOT.parents[1] / "examples/GPT-6.3-Astra-running-dog.mp4"


def read(path, ref):
    cap = cv.VideoCapture(str(path))
    frames = []
    for i in range(34):
        ok, bgr = cap.read()
        if not ok:
            raise ValueError(f"Cannot decode frame {i} in {path}")
        if i in (1, 2) or i >= 27:
            crop = bgr[148:924] if ref else bgr[:, 120:1800]
            frames.append(cv.cvtColor(crop, cv.COLOR_BGR2GRAY))
    cap.release()
    return frames


def torso_residual(neighbors):
    # Track only a small window in the back. Reproject surrounding frames into F030.
    a = neighbors[3]
    s = a.shape[1] / 1206
    mask = np.zeros_like(a)
    mask[round(307 * s) : round(365 * s), round(491 * s) : round(605 * s)] = 255
    p = cv.goodFeaturesToTrack(a, 150, 0.01, 5, mask=mask)
    ds = []
    for j, b in enumerate(neighbors):
        if j == 3:
            continue
        q, st, _ = cv.calcOpticalFlowPyrLK(a, b, p, None, winSize=(21, 21))
        sel = st.ravel() == 1
        M, inl = cv.estimateAffinePartial2D(q[sel], p[sel], ransacReprojThreshold=1.5)
        if M is None or inl.sum() < 15:
            raise ValueError("Not enough torso tracks")
        ds.append(cv.absdiff(a, cv.warpAffine(b, M, a.shape[::-1])))
    return np.median(ds, axis=0).astype("uint8")


def tiles(path, ref):
    prev, now, *neighbors = read(path, ref)
    dx = 9 if ref else 12
    bg = cv.absdiff(prev[:, dx:], now[:, :-dx])
    torso = torso_residual(neighbors)
    s = now.shape[1] / 1206
    result = []
    for residual, x, y in [(bg, 790, 295), (torso, 270, 233)]:
        roi = residual[round(y * s) : round((y + 190) * s), round(x * s) : round((x + 340) * s)]
        result.append(cv.resize(cv.convertScaleAbs(roi, alpha=4), (680, 380), interpolation=cv.INTER_LINEAR))
    return result


def board():
    canvas = np.full((990, 1420, 3), (28, 20, 14), np.uint8)

    def title(x, y, t, sz=0.72, c=(220, 220, 220)):
        cv.putText(canvas, t, (x, y), cv.FONT_HERSHEY_SIMPLEX, sz, c, 1, cv.LINE_AA)

    title(20, 39, "01    OUTER EDGE     /     FORELEG     /     BACKGROUND ALIGNED     F002")
    title(20, 545, "02    OVERLAP     /     HIND LEG OVER TORSO     /     TORSO ALIGNED     F030")
    for x, path, ref in [(20, ORIGINAL, True), (720, ROOT / "vanishing-dog-v3.mp4", False)]:
        top, bottom = tiles(path, ref)
        for y in (84, 590):
            title(
                x,
                y,
                "REFERENCE" if ref else "V3    /    ORIGINAL SPEED",
                0.69,
                (189, 222, 62) if ref else (72, 154, 255),
            )
        canvas[96:476, x : x + 680] = cv.cvtColor(top, cv.COLOR_GRAY2BGR)
        canvas[602:982, x : x + 680] = cv.cvtColor(bottom, cv.COLOR_GRAY2BGR)
    if not cv.imwrite(str(OUT / "edge-comparison.png"), canvas):
        raise OSError("Cannot save comparison")


def inspect_v3():
    # Run only as a standalone diagnostic. Resolve v3's dog.py before the v4 namesake.
    sys.path.insert(0, str(ROOT / "source/v3"))
    from dog import STRIDE, TRACKS, rot
    from render import Scene

    scene = Scene(77, 900)
    counts = {"strokes": 0, "into_background": 0, "into_other_part": 0, "either": 0}
    for i in range(round(STRIDE)):
        phase = (i / STRIDE) % 1
        labels, bones = scene.rig(phase)
        for k, ((name, origin, axes, _), field) in enumerate(zip(bones, scene.fields), 1):
            if name.endswith("-3") and name[:-2] in TRACKS:
                start, duration, *_ = TRACKS[name[:-2]]
                u = ((phase * 16 - start) % 16) / duration
                if u < 1:
                    axes = rot(0.26 * np.sin(2 * np.pi * u) * np.sin(np.pi * u)) @ axes
            lines, _ = field.project(labels, k, origin, axes)
            x, y = np.rint(lines / 16).astype(int).transpose(2, 0, 1)
            target = labels[y, x]
            external = (target == 0).any(axis=1)
            internal = ((target != 0) & (target != k)).any(axis=1)
            counts["strokes"] += len(lines)
            counts["into_background"] += int(external.sum())
            counts["into_other_part"] += int(internal.sum())
            counts["either"] += int((external | internal).sum())
    return {"frames": round(STRIDE), "v3_foreground_centerlines": counts}


if __name__ == "__main__":
    cv.setNumThreads(2)
    OUT.mkdir(parents=True, exist_ok=True)
    board()
    stats = inspect_v3()
    print(stats)
    (OUT / "stroke-crossings.json").write_text(json.dumps(stats, indent=2), encoding="utf-8")
