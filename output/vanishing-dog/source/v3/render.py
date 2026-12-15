"""Render the approved v3 rig using whole, moving strokes."""

import cv2
import numpy as np
from dog import TRACKS, pose, rot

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
    ("3677e5", 7, 3),
]
SCROLL = 12.0
DENSITY = 217
HALF = (8.0, 15.0)
BLUR = 0.94
BASE = (10, 5, 7)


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
    def __init__(self, seed, count, rig=pose, scroll=SCROLL, profile="final"):
        self.profile = profile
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
        self.period = max(12800, scroll * count + 2000)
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
            if self.profile == "final" and name.endswith("-3") and name[:-2] in TRACKS:
                # Under pressure the pad rolls relative to the joint. Preserve toe
                # targets and the silhouette. Keep each stroke's local identity.
                start, duration, *_ = TRACKS[name[:-2]]
                u = ((phase * 16 - start) % 16) / duration
                if u < 1:
                    angle = 0.26 * np.sin(2 * np.pi * u) * np.sin(np.pi * u)
                    axes = rot(angle) @ axes
            groups.append(field.project(labels, k, origin, axes))
        lines, ink = map(np.concatenate, zip(*groups))
        base = np.empty((self.height, self.width, 3), np.uint8)
        base[:] = BASE
        # Overlapping pigment passes retain some of the lower layer at intersections.
        # Each nib is angled to the stroke axis with a taper towards the dark end.
        for color, (rgb, width, _) in enumerate(INK):
            if color in (0, 7, 12, 17):
                under = base.copy()
            bgr = np.array(list(bytes.fromhex(rgb)[::-1])) * (0.865, 1.008, 1.036)
            if self.profile == "final":
                bgr *= (0.997, 1.012, 1.014)
                if color in (12, 14, 16, 18, 20):
                    bgr += (0, 9, 5)
                if color in (17, 19):
                    bgr -= (0, 12, 3)
                if color in (1, 6, 9, 13):
                    bgr += (4, 6, 0)
            if color >= 17:
                bgr *= 0.82
            batch = lines[ink == color]
            delta = batch[:, 1] - batch[:, 0]
            normal = np.column_stack((-delta[:, 1], delta[:, 0])) * 0.055
            mid = np.rint(batch[:, 0] + 0.42 * delta + normal).astype("i")
            # Dark rim extends beyond the core. A narrow edge catches the light.
            outline = np.stack([batch[:, 0], mid, batch[:, 1]], axis=1)
            cv2.polylines(base, outline, False, tint(bgr, 0.69), width, cv2.LINE_AA, 4)
            stripe = np.rint(
                np.stack([batch[:, 0] + 0.18 * delta - normal, batch[:, 1] + 0.4 * normal], axis=1)
            ).astype("i")
            cv2.polylines(base, stripe, False, tint(bgr, 1.10), width - 2, cv2.LINE_AA, 4)
            stripe[:, 0] = np.rint(batch[:, 0] + 0.5 * delta - normal).astype("i")
            stripe[:, 1] = np.rint(batch[:, 1] + 0.08 * delta - normal).astype("i")
            cv2.polylines(base, stripe, False, tint(bgr, 1.24), width - 4, cv2.LINE_AA, 4)
            if color in (6, 11, 16, 20):
                base = cv2.addWeighted(base, 0.86, under, 0.14, 0)
                if color == 11:
                    base = cv2.GaussianBlur(base, (9, 9), 1.55)
        base = cv2.GaussianBlur(base, (7, 7), BLUR)
        if self.profile == "final":
            # A little warm undertone shows through the blue and carmine.
            base = cv2.add(base, (0, 1, 1, 0))
        # Softer chroma than luma. Use the same filter on every visible surface.
        soft = cv2.GaussianBlur(base, (17, 17), 3.15 if self.profile == "study" else 3.65)
        detail = cv2.subtract(
            cv2.cvtColor(base, cv2.COLOR_BGR2GRAY), cv2.cvtColor(soft, cv2.COLOR_BGR2GRAY), dtype=cv2.CV_16S
        )
        mixed = cv2.addWeighted(base, 0.15, soft, 0.85, 0)
        return cv2.addWeighted(
            mixed,
            1,
            cv2.merge((detail, detail, detail)),
            (0.96 if self.profile == "study" else 0.94),
            0,
            dtype=cv2.CV_8U,
        )


def tint(color, gain):
    return tuple(np.clip(np.rint(color * gain), 0, 255).tolist())
