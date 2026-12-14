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
        height, width = labels.shape
        position = self.center @ axes + origin
        x, y = np.rint(position).astype(np.int32).T
        visible = labels[y.clip(0, height - 1), x.clip(0, width - 1)] == k
        return self.centerlines(position, visible, axes)

    def centerlines(self, pos, keep, axes):
        mid = pos[keep]
        delta = self.axis[keep] @ axes
        return np.rint(16 * np.stack([mid - delta, mid + delta], axis=1)).astype("i"), self.color[keep]


class Scene:
    def __init__(self, seed, count, rig=pose, scroll=SCROLL):
        self.rig = rig
        labels, bones = rig(0)
        self.height, self.width = labels.shape
        self.scroll = scroll
        if scroll <= 0 or count * scroll < self.width + 40:
            raise ValueError("The horizontal loop must cover the stage plus a 40 pixel margin.")
        self.names = [name for name, *_ in bones]
        if len(set(self.names)) != len(bones):
            raise ValueError("Each bone needs a unique stable name.")
        rng = np.random.default_rng(seed)
        self.period = scroll * count
        self.sky = Field(rng, (self.period / 2, self.height / 2 + 20))
        self.sky.center += [self.period / 2, self.height / 2]
        self.fields = [Field(rng, extent) for name, origin, axes, extent in bones]

    def render(self, index, phase):
        labels, bones = self.rig(phase)
        if labels.shape != (self.height, self.width) or [name for name, *_ in bones] != self.names:
            raise ValueError("Keep the label map size and bone order fixed, including hidden bones.")
        xy = self.sky.center.copy()
        xy[:, 0] = (xy[:, 0] - self.scroll * index + 20) % self.period - 20
        x, y = np.rint(xy).astype(np.int32).T
        sky = (x < self.width + 20) & (labels[y.clip(0, self.height - 1), x.clip(0, self.width - 1)] == 0)
        groups = [self.sky.centerlines(xy, sky, np.eye(2))]
        for k, ((name, origin, axes, _), field) in enumerate(zip(bones, self.fields), 1):
            groups.append(field.project(labels, k, origin, axes))
        lines, ink = map(np.concatenate, zip(*groups))
        base = np.empty((self.height, self.width, 3), np.uint8)
        base[:] = [12, 5, 4]
        for color, (rgb, width, _) in enumerate(INK):
            bgr = tuple(round(c * gain) for c, gain in zip(bytes.fromhex(rgb)[::-1], (0.77, 0.8, 0.89)))
            cv2.polylines(base, lines[ink == color], False, bgr, width, cv2.LINE_AA, 4)
        return cv2.GaussianBlur(base, (5, 5), 0.88)
