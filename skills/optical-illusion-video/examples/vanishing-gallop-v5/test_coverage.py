"""Validate the compositor with flat ID colors only. No texture binding or footage."""

import cv2 as cv
import numpy as np
from coverage_mask import composite, foreground, resolve
from horse import STRIDE, H, W, pose


def check(owners, colors, scale):
    h, w = (n // scale for n in owners.shape)

    def patch(k, x, y, width, height):
        return np.broadcast_to(colors[k], (height, width, 3))

    bg = patch(0, 0, 0, w, h)
    result = composite(owners, bg, patch)
    # Independent reference: color each individual sample and average in strips.
    for start in range(0, h, 48):
        ids = owners[start * scale : (start + 48) * scale]
        expected = colors[ids].reshape(-1, scale, w, scale, 3).sum(axis=(1, 3))
        expected = (expected + scale**2 // 2) // scale**2
        np.testing.assert_array_equal(result[start : start + 48], expected)


def test_three_way_seams():
    colors = np.array([[255, 0, 0], [0, 255, 0], [0, 0, 255], [255, 255, 255]], np.uint8)
    for scale in (2, 4):
        ids = np.zeros((4 * scale, 6 * scale), np.uint8)
        ids[1:-1, 1 : 3 * scale + 1] = 1
        ids[1:-1, 3 * scale + 1 : -1] = 2
        ids[2:, 4 * scale + 1 :] = 3
        check(ids, colors, scale)


def test_filtered_edges():
    # A shared line between foreground materials must never pick up the sky.
    ids = np.zeros((256, 320), np.uint8)
    ids[28:220, 32:160] = 1
    ids[28:220, 160:288] = 2
    colors = np.eye(3, dtype=np.uint8) * 255

    def patch(k, x, y, w, h):
        return np.broadcast_to(colors[k], (h, w, 3))

    data = foreground(ids, patch, 4, sigma=2.0)
    image = resolve(patch(0, 0, 0, 80, 64).copy(), data, 4)
    np.testing.assert_allclose(image.sum(axis=2), 255, atol=1)
    assert not image[32, 25:56, 0].any()
    assert np.all(np.diff(image[32, 25:56, 2].astype(int)) >= 0)
    assert np.count_nonzero(image[32, 25:56, 1] * (image[32, 25:56, 2] > 0)) >= 8


def test_horse_masks():
    colors = np.random.default_rng(77).integers(0, 256, (256, 3), dtype=np.uint8)
    for i in (0, 30, 75, 90, 105, 121, 179):
        joints, hi_joints = {}, {}
        ids, _ = pose(i / STRIDE, joints)
        hi, _ = pose(i / STRIDE, hi_joints, mask_scale=4)
        assert ids.shape == (H, W) and hi.shape == (4 * H, 4 * W)
        assert joints.keys() == hi_joints.keys()
        for name, value in joints.items():
            np.testing.assert_array_equal(value, hi_joints[name])
        check(hi, colors, 4)


if __name__ == "__main__":
    cv.setNumThreads(2)
    test_three_way_seams()
    test_filtered_edges()
    test_horse_masks()
    print("Flat colors matched exact subpixel coverage. Joint coordinates unchanged.")
