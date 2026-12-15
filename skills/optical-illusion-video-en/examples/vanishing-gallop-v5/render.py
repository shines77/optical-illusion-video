"""Independent, persistent material maps for the galloping horse."""

import cv2
import numpy as np
from coverage_mask import foreground, resolve
from horse import FRAMES, STRIDE, pose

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
PERIOD = 12600
SCALE = 4
DENSITY = 217
HALF = (8.0, 15.0)
BLUR = 1.05
BASE = (11, 6, 8)


class Field:
    """Each short stroke has one permanent position, angle and ink in a bone's local frame."""

    def __init__(self, rng, extent):
        n = round(4 * extent[0] * extent[1] / DENSITY)
        self.center = rng.uniform(-1, 1, (n, 2)) * extent
        angle = rng.uniform(0, np.pi, n)
        self.axis = np.stack((np.cos(angle), np.sin(angle)), axis=1) * rng.uniform(*HALF, (n, 1))
        weights = np.cumsum([k[2] for k in INK])
        self.color = np.searchsorted(weights, rng.integers(weights[-1], size=n), side="right")


def paint(center, axis, ink, canvas_width, height, study=False):
    base = np.empty((height, canvas_width, 3), np.uint8)
    base[:] = BASE
    # Overlapping pigment passes retain some of the lower layer at intersections.
    # Each nib is angled to the stroke axis with a taper towards the dark end.
    for color, (rgb, width, _) in enumerate(INK):
        if color in (0, 7, 12, 17):
            under = base.copy()
        bgr = np.array(list(bytes.fromhex(rgb)[::-1])) * (0.865, 1.008, 1.036)
        bgr *= (0.956, 0.949, 0.979)
        if color in (12, 14, 16, 18, 20):
            bgr += (0, 9, 5)
        if color in (17, 19):
            bgr -= (0, 12, 3)
        if color in (1, 6, 9, 13):
            bgr += (4, 6, 0)
        if color >= 17:
            bgr *= 0.82
        # Use the permanent axis as a source of variation so the nib stays
        # identical in overlapping strip tiles and in every pose.
        select = ink == color
        p = center[select]
        u = axis[select]
        length = np.linalg.norm(u, axis=1)[:, None]
        direction = u / length
        normal = np.column_stack((-direction[:, 1], direction[:, 0]))
        h = np.sin(u @ np.array([9.23, 17.61]))[:, None]
        j = np.cos(u @ np.array([18.53, 8.04]))[:, None]
        tip = (0.93 + 0.12 * h) * direction * (length + 3.1)
        cross = normal * (0.5 * width + (0.58 if study else 0.67)) * (0.99 + 0.15 * j)
        bend = 0.25 * h * cross
        slant = 2.65 * j * direction

        # Offset flat bristle impressions, with oblique, uneven ends.
        def draw(vertices, gain, pigment=bgr, canvas=base):
            pts = np.rint(16 * np.stack(vertices, axis=1)).astype("i")
            col = tint(pigment, gain)
            for poly in pts:
                cv2.fillConvexPoly(canvas, poly, col, cv2.LINE_AA, 4)

        draw(
            [
                p - tip - cross * 0.84 + slant,
                p + tip * 0.82 - cross + slant,
                p + tip - 0.58 * cross,
                p + tip + 0.8 * cross - slant,
                p + cross + bend,
                p - tip + 0.85 * cross - slant,
            ],
            0.76,
        )
        draw(
            [
                p - tip * 0.84 - cross * 0.65 + slant,
                p + tip * 0.88 - cross * 0.93 + slant,
                p + tip + 0.46 * cross - slant,
                p - tip * 0.59 + 0.78 * cross - slant,
            ],
            1.12,
        )
        draw(
            [
                p - tip * 0.34 - cross * 0.45,
                p + tip * 0.78 - cross * 0.68 + slant,
                p + tip * 0.95 + 0.27 * cross,
                p - tip * 0.28 + 0.39 * cross,
            ],
            1.14,
        )
        if color in (6, 11, 16, 20):
            base = cv2.addWeighted(base, 0.86, under, 0.14, 0)
            if color == 11:
                base = cv2.GaussianBlur(base, (9, 9), 1.55)
    base = cv2.GaussianBlur(base, (7, 7), BLUR)
    # A little warm undertone shows through the blue and carmine.
    base = cv2.add(base, (0, 0, 1, 0) if study else (2, 2, 2, 0))
    # Softer chroma than luma. Use the same filter on every visible surface.
    soft = cv2.GaussianBlur(base, (17, 17), 3.25)
    detail = cv2.subtract(
        cv2.cvtColor(base, cv2.COLOR_BGR2GRAY), cv2.cvtColor(soft, cv2.COLOR_BGR2GRAY), dtype=cv2.CV_16S
    )
    mixed = cv2.addWeighted(base, 0.30, soft, 0.70, 0)
    return cv2.addWeighted(
        mixed,
        1,
        cv2.merge((detail, detail, detail)),
        0.94,
        0,
        dtype=cv2.CV_8U,
    )


def tint(color, gain):
    return tuple(np.clip(np.rint(color * gain), 0, 255).tolist())


def hoof_offset(texture, extent):
    """Choose once in local space. Match luma and contrast, then favor detail along slip."""
    gray = cv2.cvtColor(texture, cv2.COLOR_BGR2GRAY).astype(np.float32)
    x, y = extent
    best, offset = -1, (0, 0)
    # An interior patch stays clear of the sloping toe and the overlapping pastern.
    for dx in range(-34, 35, 2):
        for dy in range(-34, 35, 2):
            patch = gray[y - 38 + dy : y - 5 + dy, x - 23 + dx : x + 24 + dx]
            if abs(patch.mean() - 53) > 2.2 or abs(patch.std() - 43) > 3:
                continue
            # 14 px/frame background minus 10.31 px/frame contact motion.
            score = np.abs(patch[:, 4:] - patch[:, :-4]).mean()
            if score > best:
                best, offset = score, (dx, dy)
    return offset


class Scene:
    def __init__(self, seed=77, period=PERIOD, sigma=2.8, study=False):
        self.sigma = sigma
        if period != PERIOD:
            raise ValueError("The horse loop requires a 14 px/frame background.")
        self.period = period
        rng = np.random.default_rng(seed)
        # Paint overlapping tiles so that
        # the same strokes and filter support span both sides of the wrap.
        sky = Field(rng, (6400, H // 2 + 20))
        sky.center += [6400, H // 2]
        xy = sky.center.copy()
        xy[:, 0] = (xy[:, 0] + 20) % 12800 - 20
        keep = xy[:, 0] < period - 20
        xy = xy[keep]
        sky_axis, sky_ink = sky.axis[keep], sky.color[keep]
        strip = np.empty((H, period, 3), np.uint8)
        pad = 48
        for x in range(0, period, 1024):
            width = min(1024, period - x)
            local = xy.copy()
            local[:, 0] = (local[:, 0] - x + pad) % period
            select = local[:, 0] < width + 2 * pad
            tile = paint(local[select], sky_axis[select], sky_ink[select], width + 2 * pad, H, study)
            strip[:, x : x + width] = tile[:, pad : pad + width]
        self.strip = np.concatenate((strip, strip[:, : W + 4]), axis=1)
        self.maps = []
        self.offsets = []
        for name, _, _, extent in pose(0)[1]:
            field = Field(rng, extent)
            self.maps.append(
                paint(field.center + extent, field.axis, field.color, 2 * extent[0], 2 * extent[1], study)
            )

            self.offsets.append(hoof_offset(self.maps[-1], extent) if name.endswith("-hoof") else (0, 0))

    def layer(self, index):
        phase = (index % STRIDE) / STRIDE
        boxes = {}
        owners, bones = pose(phase, mask_scale=SCALE, bounds=boxes)

        def sample(k, x, y, w, h):
            _, origin, axes, extent = bones[k - 1]
            # Inverse sample at output pixel centers. All filtering stays on this map.
            affine = np.column_stack([axes, axes @ ([x, y] - origin) + extent + self.offsets[k - 1]])
            return cv2.warpAffine(
                self.maps[k - 1],
                affine,
                (w, h),
                flags=cv2.INTER_CUBIC | cv2.WARP_INVERSE_MAP,
                borderMode=cv2.BORDER_REFLECT_101,
            )

        return foreground(owners, sample, SCALE, boxes, self.sigma)

    def background(self, index):
        x, f = divmod((index % FRAMES) * self.period, FRAMES)
        a = self.strip[:, x : x + W]
        if not f:
            return a.copy()
        return cv2.addWeighted(a, 1 - f / FRAMES, self.strip[:, x + 1 : x + 1 + W], f / FRAMES, 0)

    def render(self, index, layer=None):
        return resolve(self.background(index), self.layer(index) if layer is None else layer, SCALE)
