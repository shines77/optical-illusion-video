"""Check a self-contained Dog v1 example against the procedural skeleton."""

import argparse
from pathlib import Path

import cv2 as cv
import numpy as np
from dog import pose
from render import Scene

cv.setNumThreads(2)


def tracking(movie, stride):
    cap = cv.VideoCapture(str(movie))
    patches = []
    for i in range(stride):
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
        for i, (x, visible) in enumerate(patches):
            y, seen = patches[(i + 4 * n) % len(patches)]
            use = visible & seen
            if use.mean() > 0.70:
                scores.append(np.corrcoef(x[use], y[use])[0, 1])
        print(
            f"Dog v1 interval={n / 60:.2f}s, median local correlation={np.median(scores):.3f}, n={len(scores)}"
        )


def check(movie, diagnostic):
    sc = Scene(77, 900)
    assert np.array_equal(sc.render(0, 0), sc.render(900, 0))
    masks = []
    for i in range(180):
        label, bones = pose(i / 180)
        assert len(bones) == 33
        for k, (name, center, axes, ext) in enumerate(bones, 1):
            assert np.allclose(axes @ axes.T, np.eye(2))
            x, y = np.rint(center).astype(int)
            r = int(np.linalg.norm(ext)) + 25
            y0, x0 = max(0, y - r), max(0, x - r)
            yy, xx = np.nonzero(label[y0 : y + r, x0 : x + r] == k)
            if len(yy):
                local = (np.stack([xx + x0, yy + y0], axis=1) - center) @ axes.T
                assert (np.abs(local).max(axis=0) <= ext).all(), (i, name)
        masks.append(cv.resize(np.uint8(label != 0) * 255, (960, 540), interpolation=cv.INTER_NEAREST))

    def metric(a, b, m):
        err = cv.absdiff(a[:, 7:], b[:, :-7])
        predicted = cv.blur(err, (15, 15)) > 16
        truth = m[:, :-7] > 0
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
    first = last = None
    i = 0
    while True:
        ok, f = cap.read()
        if not ok:
            break
        assert f.shape == (1080, 1920, 3)
        gray = cv.cvtColor(cv.resize(f, (960, 540), interpolation=cv.INTER_AREA), cv.COLOR_BGR2GRAY)
        if i == 0:
            first = gray
        else:
            metrics.append(metric(last, gray, masks[i % 180]))
        if i in (1, 210, 420, 630, 840, 899):
            residual = cv.convertScaleAbs(cv.blur(cv.absdiff(last[:, 7:], gray[:, :-7]), (8, 8)), alpha=5)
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
    metrics.append(metric(last, first, masks[0]))
    print("900 frames decoded, 33 texture fields, loop boundary IoU", round(metrics[-1][0], 3))
    print("motion IoU, luma gap, overall luma: mean", np.round(np.mean(metrics, axis=0), 3))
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
        ap.error("Expected the Dog v1 MP4 file")
    if args.diagnostic and (args.diagnostic.exists() or args.diagnostic.suffix.lower() != ".jpg"):
        ap.error("Choose an unused .jpg path")
    check(args.video, args.diagnostic)
    tracking(args.video, 180)
