"""Resolve antialiased material edges from subpixel ownership, including self-occlusion."""

import cv2 as cv
import numpy as np


def foreground(owners, sample, scale, bounds=None, sigma=0):
    """Return visible pixel indices, BGR sample sums and uncovered sample counts.

    sample(part_id, x, y, w, h) supplies an opaque, uncut uint8 BGR patch.
    Apply all texture filtering separately before resolving ownership.
    Optional bounds are conservative high-resolution primitive rectangles.
    """
    hh, ww = owners.shape
    if scale not in (2, 4) or hh % scale or ww % scale or owners.dtype != np.uint8:
        raise ValueError("Expected a 2x or 4x uint8 ownership map.")
    area = scale**2
    # Only soften the coverage, never the material maps. Convolution of the
    # partition of unity preserves the sum of all weights, including sky.
    pad = int(np.ceil(3 * sigma))
    total = np.zeros((hh // scale, ww // scale, 3), np.float32 if pad else np.uint16)
    count = np.zeros(total.shape[:2], np.uint8)
    for part in range(1, int(owners.max()) + 1):
        a, c, d, e = bounds[part] if bounds is not None else (0, 0, ww, hh)
        mask = cv.compare(owners[c:e, a:d], part, cv.CMP_EQ)
        l, t, width, height = cv.boundingRect(mask)
        if not width:
            continue
        left, top = l + a, t + c
        x, y = max(0, left // scale - pad), max(0, top // scale - pad)
        right = min(ww // scale, (left + width + scale - 1) // scale + pad)
        bottom = min(hh // scale, (top + height + scale - 1) // scale + pad)
        roi = np.s_[y:bottom, x:right]
        hi = owners[y * scale : bottom * scale, x * scale : right * scale]
        bits = cv.bitwise_and(cv.compare(hi, part, cv.CMP_EQ), area)
        votes = cv.resize(bits, (right - x, bottom - y), interpolation=cv.INTER_AREA)
        patch = sample(part, x, y, right - x, bottom - y)
        if patch.shape != total[roi].shape or patch.dtype != np.uint8:
            raise ValueError(f"Invalid opaque patch for material {part}")
        count[roi] += votes
        if pad:
            votes = cv.GaussianBlur(
                votes.astype(np.float32), (2 * pad + 1, 2 * pad + 1), sigma, borderType=cv.BORDER_CONSTANT
            )
        total[roi] += votes[:, :, None] * patch.astype(total.dtype)
    if count.sum() != cv.countNonZero(owners) or count.max() > area:
        raise ValueError("Visibility bounds lost samples or double counted a layer.")
    if pad:
        count = cv.GaussianBlur(
            count.astype(np.float32), (2 * pad + 1, 2 * pad + 1), sigma, borderType=cv.BORDER_CONSTANT
        )
    ids = np.flatnonzero(count).astype(np.int32)
    return ids, total.reshape(-1, 3)[ids], area - count.ravel()[ids]


def resolve(background, data, scale):
    """Composite onto a fresh background, using exact coverage at silhouettes."""
    ids, sums, uncovered = data
    area = scale**2
    pixels = background.reshape(-1, 3)
    mixed = sums + pixels[ids].astype(sums.dtype) * uncovered[:, None]
    if sums.dtype == np.float32:
        pixels[ids] = cv.convertScaleAbs(mixed, alpha=1 / area)
    else:
        pixels[ids] = (mixed + area // 2) // area
    return background


def composite(owners, background, sample):
    h, w, channels = background.shape
    scale = owners.shape[0] // h
    if owners.shape != (h * scale, w * scale) or channels != 3 or background.dtype != np.uint8:
        raise ValueError("Incompatible background.")
    return resolve(background.copy(), foreground(owners, sample, scale), scale)
