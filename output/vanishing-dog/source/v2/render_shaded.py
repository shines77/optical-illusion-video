"""Render the approved v2 rig using whole, moving strokes."""

import cv2
import numpy as np
from dog import pose

W, H = 1920, 1080
FPS = 60
# RGB, width in pixels, probability. Each depth group has a distinct exposure.
# The darkest level is painted first. The order within levels mixes all hues.
INK = [
    ("101e58", 8, 9),
    ("490116", 8, 8),
    ("141a49", 7, 6),
    ("64482b", 6, 3),
    ("163555", 7, 4),
    ("1a378a", 8, 8),
    ("700913", 7, 7),
    ("726438", 6, 4),
    ("194571", 8, 6),
    ("a90018", 7, 7),
    ("2148b2", 7, 8),
    ("a27a40", 6, 5),
    ("34658c", 7, 5),
    ("bd0a20", 7, 4),
    ("2c64e7", 7, 5),
    ("ce9f53", 6, 4),
    ("468cbd", 7, 4),
    ("fadb53", 6, 3),
    ("729eb7", 6, 1),
    ("eee79d", 6, 2),
    ("3272e4", 7, 3),
]
SCROLL = 9 * 1680 / 1206
DENSITY = 222
HALF = (8.7, 14.2)
BLUR = 0.93
BASE = (12, 6, 7)


class Field:
    """Each short stroke has one permanent position, angle and ink in a bone's local frame."""

    def __init__(self, rng, extent):
        n = round(4 * extent[0] * extent[1] / DENSITY)
        self.center = rng.uniform(-1, 1, (n, 2)) * extent
        angle = rng.uniform(0, np.pi, n)
        self.axis = np.stack((np.cos(angle), np.sin(angle)), axis=1) * rng.uniform(*HALF, (n, 1))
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
        if scroll <= 0 or count <= 0:
            raise ValueError("Use positive speed and frame count.")
        self.names = [name for name, *_ in bones]
        if len(set(self.names)) != len(bones):
            raise ValueError("Each bone needs a unique stable name.")
        rng = np.random.default_rng(seed)
        self.period = max(12000, scroll * count + 2000)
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
        base[:] = BASE
        for color, (rgb, width, _) in enumerate(INK):
            bgr = tuple(round(c * g) for c, g in zip(bytes.fromhex(rgb)[::-1], (0.745, 0.88, 0.948)))
            if color >= 17:
                bgr = tuple(round(v * 0.917) for v in bgr)
            if color == 10:
                base = cv2.GaussianBlur(base, (7, 7), 1.25)
            batch = lines[ink == color]
            # Staggered highlight and soft end shading stay rigid in each local frame.
            cv2.polylines(base, batch, False, tuple(round(v * 0.77) for v in bgr), width, cv2.LINE_AA, 4)
            lit = batch.copy()
            lit[:, 0] = np.rint(batch[:, 0] * 0.77 + batch[:, 1] * 0.23).astype("i")
            cv2.polylines(base, lit, False, tuple(round(v * 1.015) for v in bgr), width - 1, cv2.LINE_AA, 4)
            lit[:, 0] = np.rint(batch[:, 0] * 0.39 + batch[:, 1] * 0.61).astype("i")
            cv2.polylines(
                base,
                lit,
                False,
                tuple(min(255, round(v * 1.175 + 2)) for v in bgr),
                width - 3,
                cv2.LINE_AA,
                4,
            )
        return cv2.GaussianBlur(base, (9, 9), BLUR)
