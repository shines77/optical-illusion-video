"""Verify the default 15-second horse loop, motion and sampled paused frames."""

import argparse
import json
from pathlib import Path

import cv2 as cv
import numpy as np
from horse import FRAMES, STRIDE, pose
from render import PERIOD, Scene


def tracking(movie, stride):
    cap = cv.VideoCapture(str(movie))
    patches = []
    for i in range(round(stride)):
        ok, frame = cap.read()
        assert ok
        phase = i / stride
        labels, bones = pose(phase)
        gray = cv.cvtColor(frame, cv.COLOR_BGR2GRAY)
        for k, (name, center, axes, ext) in enumerate(bones, 1):
            if not (name.startswith(("near-", "far-")) and name.endswith("-cannon")):
                continue
            # Measure the interior of each bone in its own moving frame.
            u, w = np.mgrid[-32:33, -11:12]
            xy = np.float32(np.stack([u, w], axis=-1) @ axes + center)
            owner = k
            keep = cv.remap(labels, xy, None, cv.INTER_NEAREST) == owner
            patch = cv.remap(gray, xy, None, cv.INTER_LINEAR)
            patches.append((patch, keep))
    cap.release()
    results = {}
    for n in [3, 6, 12]:
        scores = []
        for i, (x, visible) in enumerate(patches[: -4 * n]):
            y, seen = patches[i + 4 * n]
            use = visible & seen
            if use.mean() > 0.70:
                scores.append(np.corrcoef(x[use], y[use])[0, 1])
        results[str(n)] = round(float(np.median(scores)), 5)
    return results


def measure(movie, diagnostic):
    cap = cv.VideoCapture(str(movie))
    assert cap.isOpened() and cap.get(cv.CAP_PROP_FPS) == 60
    first = last = None
    metrics = []
    rows = []
    lo, f = divmod(PERIOD, FRAMES)
    for i in range(FRAMES + 1):
        if i == FRAMES:
            assert not cap.read()[0]
            g = first
        else:
            ok, bgr = cap.read()
            if not ok or bgr.shape != (1080, 1920, 3):
                raise ValueError(f"Missing or incorrectly sized frame {i}")
            g = cv.cvtColor(bgr, cv.COLOR_BGR2GRAY)
        if i == 0:
            first = last = g
            continue
        delta = cv.absdiff(last, g)
        aligned = cv.addWeighted(last[:, lo:-1], 1 - f / FRAMES, last[:, lo + 1 :], f / FRAMES, 0)
        d = cv.absdiff(aligned, g[:, : -lo - 1])
        m, _ = pose((i % STRIDE) / STRIDE)
        pred = cv.compare(cv.blur(d, (21, 21)), 16, cv.CMP_GT)
        truth = cv.compare(m[:, : d.shape[1]], 0, cv.CMP_NE)
        iou = cv.countNonZero(pred & truth) / cv.countNonZero(pred | truth)
        gap = abs(cv.mean(g, mask=m)[0] - cv.mean(g, mask=cv.compare(m, 0, cv.CMP_EQ))[0])
        metrics.append((delta.mean(), d.mean(), d[:48].mean(), iou, gap))
        if i in (2, 32, 82, 121, 163, 899):
            tile = cv.resize(
                cv.convertScaleAbs(cv.blur(d, (9, 9)), alpha=4), (552, 310), interpolation=cv.INTER_AREA
            )
            rows.append(
                np.hstack(
                    [
                        cv.resize(bgr, (552, 310), interpolation=cv.INTER_AREA),
                        cv.cvtColor(tile, cv.COLOR_GRAY2BGR),
                    ]
                )
            )
        last = g
    cap.release()
    m = np.array(metrics)
    joins = m[STRIDE - 1 :: STRIDE]
    # Raw, motion-compensated and background-only changes should stay in family.
    assert np.allclose(joins[-1, :2], np.median(joins[:-1, :2], axis=0), rtol=0.12)
    assert joins[-1, 2] < max(2, np.max(joins[:-1, 2]) * 1.25)
    if diagnostic:
        assert cv.imwrite(str(diagnostic), np.vstack(rows))
    return {
        "frames": FRAMES,
        "fps": 60,
        "stride": STRIDE,
        "virtual_frame_matches": True,
        "mean_motion_iou": round(float(m[:, 3].mean()), 4),
        "mean_abs_gray_gap": round(float(m[:, 4].mean()), 4),
        "join_columns": ["gray_change", "motion_residual", "background_residual"],
        "stride_joins_last_is_seam": np.round(joins[:, :3], 4).tolist(),
        "local_correlation_by_interval_frames": tracking(movie, STRIDE),
    }


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("movie", type=Path)
    ap.add_argument("--diagnostic", type=Path)
    ap.add_argument("--json", type=Path)
    args = ap.parse_args()
    cv.setNumThreads(2)
    scene = Scene()
    assert np.array_equal(scene.render(0), scene.render(FRAMES))
    report = json.dumps(measure(args.movie, args.diagnostic), indent=2)
    print(report)
    if args.json:
        args.json.write_text(report, encoding="utf8")
