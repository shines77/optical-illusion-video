"""Encode a kinetic camouflage loop using whole, moving strokes."""

import cv2
import numpy as np
from horse import pose

W, H = 1920, 1080
FPS = 60
# RGB, stroke thickness, relative abundance. Dim strokes give the field depth.
INK = [
    ("162953", 6, 9),
    ("792434", 6, 5),
    ("154176", 6, 8),
    ("ac3125", 5, 6),
    ("287ab7", 5, 9),
    ("2457b8", 6, 8),
    ("e64b30", 5, 5),
    ("70b4ce", 4, 5),
    ("f6bb53", 5, 6),
    ("24468d", 6, 6),
    ("bf3431", 6, 6),
    ("2163bb", 6, 7),
    ("ffd477", 4, 4),
    ("4698cb", 4, 4),
    ("153d8b", 6, 6),
]


SCROLL = 14
DENSITY = 125


class Field:
    """Each short stroke has one permanent position, angle and ink in a bone's local frame."""

    def __init__(self, rng, extent):
        n = round(4 * extent[0] * extent[1] / DENSITY)
        self.center = rng.uniform(-1, 1, (n, 2)) * extent
        angle = rng.uniform(0, np.pi, n)
        self.axis = np.stack((np.cos(angle), np.sin(angle)), axis=1) * rng.uniform(6, 11, (n, 1))
        weights = np.cumsum([k[2] for k in INK])
        self.color = np.searchsorted(weights, rng.integers(weights[-1], size=n), side="right")

    def project(self, labels, k, origin, axes):
        position = self.center @ axes + origin
        x, y = np.rint(position).astype(np.int32).T
        visible = labels[y.clip(0, H - 1), x.clip(0, W - 1)] == k
        return self.centerlines(position, visible, axes)

    def centerlines(self, pos, keep, axes):
        mid = pos[keep]
        delta = self.axis[keep] @ axes
        return np.rint(16 * np.stack([mid - delta, mid + delta], axis=1)).astype("i"), self.color[keep]


class Scene:
    def __init__(self, seed, count):
        rng = np.random.default_rng(seed)
        self.period = SCROLL * count
        self.sky = Field(rng, (self.period / 2, H / 2 + 20))
        self.sky.center += [self.period / 2, H / 2]
        self.fields = [Field(rng, extent) for name, origin, axes, extent in pose(0)[1]]

    def render(self, index, phase):
        labels, bones = pose(phase)
        xy = self.sky.center.copy()
        xy[:, 0] = (xy[:, 0] - SCROLL * index + 20) % self.period - 20
        x, y = np.rint(xy).astype(np.int32).T
        sky = (x < W + 20) & (labels[y.clip(0, H - 1), x.clip(0, W - 1)] == 0)
        groups = [self.sky.centerlines(xy, sky, np.eye(2))]
        for k, ((name, origin, axes, _), field) in enumerate(zip(bones, self.fields), 1):
            groups.append(field.project(labels, k, origin, axes))
        lines, ink = map(np.concatenate, zip(*groups))
        base = np.empty((H, W, 3), np.uint8)
        base[:] = [12, 5, 4]
        for color, (rgb, width, _) in enumerate(INK):
            bgr = tuple(round(c * gain) for c, gain in zip(bytes.fromhex(rgb)[::-1], (0.77, 0.8, 0.89)))
            cv2.polylines(base, lines[ink == color], False, bgr, width, cv2.LINE_AA, 4)
        return cv2.GaussianBlur(base, (5, 5), 0.88)
