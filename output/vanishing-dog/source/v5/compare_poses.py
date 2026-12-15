"""Verify that v5 reuses v4 poses, including subpixel masks."""

import importlib.util
from pathlib import Path

import dog
import numpy as np


def previous():
    path = Path(__file__).resolve().parents[1] / "v4/dog.py"
    spec = importlib.util.spec_from_file_location("dog_v4", path)
    rig = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(rig)
    return rig


if __name__ == "__main__":
    before = previous()
    for i in range(dog.STRIDE):
        a, b = {}, {}
        old, _ = before.pose(i / dog.STRIDE, a, mask_scale=4)
        new, _ = dog.pose(i / dog.STRIDE, b, mask_scale=4)
        assert np.array_equal(old, new) and a.keys() == b.keys()
        for k, v in a.items():
            assert np.array_equal(v, b[k]), (i, k)
    print("180 phases: all joints and 4x ownership identical to v4.")
