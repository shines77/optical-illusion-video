"""Resolve antialiased material edges from subpixel ownership, including self-occlusion."""

import cv2 as cv
import numpy as np


def composite(owners, background, sample):
    """sample(part_id, x, y, w, h) supplies an opaque, uncut uint8 BGR patch.

    Generate strokes past every patch edge before cropping. Do not use the
    stroke center to decide visibility, even for the background. Filter each
    material separately before calling this function.
    """
    h, w, channels = background.shape
    scale = owners.shape[0] // h
    if (
        scale not in (2, 4)
        or owners.shape != (h * scale, w * scale)
        or owners.dtype != np.uint8
        or channels != 3
        or background.dtype != np.uint8
    ):
        raise ValueError("Expected 2x or 4x uint8 ownership and an opaque uint8 BGR background.")
    # Resolve ownership before averaging. Each subpixel belongs to exactly
    # one material, so an interior seam cannot pick up the background.
    area = scale**2
    total = background.astype(np.int32) * area
    for part in range(1, int(owners.max()) + 1):
        mask = cv.compare(owners, part, cv.CMP_EQ)
        left, top, width, height = cv.boundingRect(mask)
        if not width:
            continue
        x, y = left // scale, top // scale
        right = (left + width + scale - 1) // scale
        bottom = (top + height + scale - 1) // scale
        roi = np.s_[y:bottom, x:right]
        hi = mask[y * scale : bottom * scale, x * scale : right * scale]
        # An area average of 0 and scale**2 is the exact number of covered samples.
        bits = cv.bitwise_and(hi, area)
        votes = cv.resize(bits, (right - x, bottom - y), interpolation=cv.INTER_AREA)
        patch = sample(part, x, y, right - x, bottom - y)
        if patch.shape != background[roi].shape or patch.dtype != np.uint8:
            raise ValueError(f"Invalid opaque patch for material {part}")
        delta = patch.astype(np.int16) - background[roi]
        total[roi] += votes[:, :, None] * delta
    return ((total + area // 2) // area).astype(np.uint8)
