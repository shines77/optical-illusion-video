"""Check a self-contained Dog v3 example against the procedural skeleton."""

import argparse
from pathlib import Path

import cv2 as cv
import numpy as np
from dog import STRIDE, pose
from render import SCROLL

cv.setNumThreads(2)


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
            if not (name.startswith(("near-", "far-")) and name.endswith("-2")):
                continue
            # Measure the interior of each bone in its own moving frame.
            u, w = np.mgrid[-32:33, -11:12]
            xy = np.float32(np.stack([u, w], axis=-1) @ axes + center)
            owner = k
            keep = cv.remap(labels, xy, None, cv.INTER_NEAREST) == owner
            patch = cv.remap(gray, xy, None, cv.INTER_LINEAR)
            patches.append((patch, keep))
    cap.release()
    for n in [3, 6, 12]:
        scores = []
        for i, (x, visible) in enumerate(patches[: -4 * n]):
            y, seen = patches[i + 4 * n]
            use = visible & seen
            if use.mean() > 0.70:
                scores.append(np.corrcoef(x[use], y[use])[0, 1])
        print(
            f"Dog v3 interval={n / 60:.2f}s, median local correlation={np.median(scores):.3f}, n={len(scores)}"
        )


def check(movie, diagnostic):
    dx = int(SCROLL / 2)
    assert dx * 2 == SCROLL

    def mask(i):
        label, bones = pose((i / STRIDE) % 1)
        assert len(bones) == 31
        for k, (name, center, axes, ext) in enumerate(bones, 1):
            assert np.allclose(axes @ axes.T, np.eye(2))
            # Inspect field extents through one full cycle. Check the actual masks on every frame.
            if i >= round(STRIDE):
                continue
            x, y = np.rint(center).astype(int)
            r = int(np.linalg.norm(ext)) + 25
            y0, x0 = max(0, y - r), max(0, x - r)
            yy, xx = np.nonzero(label[y0 : y + r, x0 : x + r] == k)
            if len(yy):
                local = (np.stack([xx + x0, yy + y0], axis=1) - center) @ axes.T
                assert (np.abs(local).max(axis=0) <= ext).all(), (i, name)
        return cv.resize(np.uint8(label != 0) * 255, (960, 540), interpolation=cv.INTER_NEAREST)

    def metric(a, b, m):
        err = cv.absdiff(a[:, dx:], b[:, :-dx])
        predicted = cv.blur(err, (15, 15)) > 16
        truth = m[:, :-dx] > 0
        actual = cv.mean(b, mask=m)[0]
        outside = cv.mean(b, mask=255 - m)[0]
        return (
            np.count_nonzero(predicted & truth) / np.count_nonzero(predicted | truth),
            abs(actual - outside),
            b.mean(),
        )

    cap = cv.VideoCapture(str(movie))
    metrics = []
    views = []
    last = None
    i = 0
    while True:
        ok, f = cap.read()
        if not ok:
            break
        assert f.shape == (1080, 1920, 3)
        gray = cv.cvtColor(cv.resize(f, (960, 540), interpolation=cv.INTER_AREA), cv.COLOR_BGR2GRAY)
        truth = mask(i)
        if i > 0:
            metrics.append(metric(last, gray, truth))
        if i in (1, 210, 420, 630, 840, 899):
            residual = cv.convertScaleAbs(cv.blur(cv.absdiff(last[:, dx:], gray[:, :-dx]), (8, 8)), alpha=5)
            views.append(
                np.hstack(
                    [
                        cv.resize(f, (552, 310), interpolation=cv.INTER_AREA),
                        cv.cvtColor(
                            cv.resize(residual, (552, 310), interpolation=cv.INTER_AREA), cv.COLOR_GRAY2BGR
                        ),
                    ]
                )
            )
        last = gray
        i += 1
    assert i == 900 and cap.get(cv.CAP_PROP_FPS) == 60
    cap.release()
    print("900 frames decoded, 31 texture fields. No end-to-start comparison for the non-looping cut.")
    print("motion IoU, absolute luma gap, overall luma: mean", np.round(np.mean(metrics, axis=0), 3))
    print(
        "motion IoU, absolute luma gap, overall luma: p05, p50, p95",
        np.round(np.percentile(metrics, [5, 50, 95], axis=0), 3),
    )
    if diagnostic:
        diagnostic.parent.mkdir(parents=True, exist_ok=True)
        with diagnostic.open("xb") as output:
            output.write(cv.imencode(".jpg", np.vstack(views), [1, 96])[1].tobytes())


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("video", type=Path)
    ap.add_argument("--diagnostic", type=Path)
    args = ap.parse_args()
    if not args.video.is_file():
        ap.error("Expected the Dog v3 MP4 file")
    if args.diagnostic and (args.diagnostic.exists() or args.diagnostic.suffix.lower() != ".jpg"):
        ap.error("Choose an unused .jpg path")
    check(args.video, args.diagnostic)
    tracking(args.video, STRIDE)
