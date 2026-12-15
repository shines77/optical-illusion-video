"""Close the v3 background without resampling the approved strokes. Verify the seam."""

import argparse
import json
from pathlib import Path

import cv2 as cv
import numpy as np
from dog import STRIDE
from render import SCROLL, Scene

LOOP_SPEED = SCROLL * STRIDE / 180


def phase(i, frames, cycles):
    return (i * cycles % frames) / frames


class LoopScene(Scene):
    def __init__(self, seed, count, scroll=LOOP_SPEED, profile="final"):
        super().__init__(seed, count, scroll=scroll, profile=profile)
        # Keep the original random sequence for all bones and the entire first viewport.
        period = round(count * scroll)
        if period < self.width + 40 or abs(period - count * scroll) > 1e-6:
            raise ValueError("The seamless strip must cover the viewport and have integer width.")
        x = (self.sky.center[:, 0] + 20) % self.period - 20
        keep = x < period - 20
        self.sky.center = self.sky.center[keep]
        self.sky.center[:, 0] = x[keep]
        self.sky.axis = self.sky.axis[keep]
        self.sky.color = self.sky.color[keep]
        self.period = period


def verify(movie, frames, cycles):
    if (frames, cycles) != (900, 5):
        raise ValueError("This check applies to the 900-frame, five-stride v3 loop.")
    cv.setNumThreads(2)
    scene = LoopScene(77, frames)
    first = scene.render(0, phase(0, frames, cycles))
    assert np.array_equal(first, scene.render(frames, phase(frames, frames, cycles)))
    assert np.array_equal(first, Scene(77, 900).render(0, 0))
    cap = cv.VideoCapture(str(movie))
    assert cap.isOpened() and cap.get(cv.CAP_PROP_FPS) == 60
    pairs = []
    last = start = None
    step = int(LOOP_SPEED)
    blend = LOOP_SPEED - step
    for i in range(frames + 1):
        if i < frames:
            ok, bgr = cap.read()
            assert ok and bgr.shape == (1080, 1920, 3)
            g = cv.cvtColor(bgr, cv.COLOR_BGR2GRAY)
            if i == 0:
                start = g
        else:
            assert not cap.read()[0]
            g = start
        if i:
            aligned = cv.absdiff(
                cv.addWeighted(last[:, step:-1], 1 - blend, last[:, step + 1 :], blend, 0), g[:, : -step - 1]
            )
            pairs.append([cv.absdiff(last, g).mean(), aligned.mean(), aligned[:48].mean()])
        last = g
    cap.release()
    values = np.array(pairs)
    lo, mid, hi = np.percentile(values[:-1], [1, 50, 99], axis=0)
    # Do not allow a duplicated last frame, a reset in the field or a pose jump.
    assert np.all(values[-1, :2] >= lo[:2] * 0.8) and np.all(values[-1, :2] <= hi[:2] * 1.2)
    assert values[-1, 2] < max(2, hi[2] * 1.2)
    return {
        "frames": frames,
        "cycles": cycles,
        "seconds": frames / 60,
        "stride": frames / cycles,
        "scroll": LOOP_SPEED,
        "raw_frame_N_equals_frame_0": True,
        "first_matches_original_render": True,
        "columns": ["raw_gray_change", "motion_after_alignment", "aligned_background"],
        "p01": lo.round(4).tolist(),
        "median": mid.round(4).tolist(),
        "p99": hi.round(4).tolist(),
        "last_to_first": values[-1].round(4).tolist(),
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("movie", type=Path)
    parser.add_argument("--frames", type=int, required=True)
    parser.add_argument("--cycles", type=int, default=5)
    args = parser.parse_args()
    print(json.dumps(verify(args.movie, args.frames, args.cycles), indent=2))
