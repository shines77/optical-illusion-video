"""Check the encoded loop and compare cannon-bone texture tracking with v2."""

import sys
from pathlib import Path

import cv2 as cv
import numpy as np
from horse import pose
from render import Scene

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "source"))
from v2.horse import gallop as old_pose

OUT = ROOT / "analysis/v3"
cv.setNumThreads(2)


def tracking(version, stride):
    cap = cv.VideoCapture(str(ROOT / f"vanishing-gallop-v{version}.mp4"))
    patches = []
    for i in range(stride):
        ok, frame = cap.read()
        assert ok
        phase = i / stride
        labels, bones = pose(phase)
        if version == 2:
            labels = old_pose(phase)[0]
        gray = cv.cvtColor(frame, cv.COLOR_BGR2GRAY)
        for k, (name, center, axes, ext) in enumerate(bones, 1):
            if not name.endswith("-cannon"):
                continue
            # Measure the interior of each bone in its own moving frame.
            u, w = np.mgrid[-47:48, -13:14]
            xy = np.float32(np.stack([u, w], axis=-1) @ axes + center)
            owner = (
                k
                if version == 3
                else {"far-hind": 2, "near-hind": 3, "far-fore": 4, "near-fore": 5}[name[:-7]]
            )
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
            f"v{version} interval={n / 60:.2f}s, median local correlation={np.median(scores):.3f}, n={len(scores)}"
        )


def check():
    sc = Scene(77, 900)
    assert np.array_equal(sc.render(0, 0), sc.render(900, 0))
    masks = []
    for i in range(180):
        label, bones = pose(i / 180)
        assert len(bones) == 38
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

    cap = cv.VideoCapture(str(ROOT / "vanishing-gallop-v3.mp4"))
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
    print("900 frames decoded, 38 rigid bones, loop boundary IoU", round(metrics[-1][0], 3))
    print("motion IoU, luma gap, overall luma: mean", np.round(np.mean(metrics, axis=0), 3))
    cv.imwrite(str(OUT / "motion-analysis-v3.jpg"), np.vstack(views), [1, 96])


if __name__ == "__main__":
    check()
    tracking(2, 169)
    tracking(3, 180)
