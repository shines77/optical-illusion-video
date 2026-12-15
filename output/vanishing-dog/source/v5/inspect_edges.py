"""Estimate torso motion across seven consecutive decoded frames."""

import cv2 as cv
import numpy as np


def torso_residual(neighbors):
    # Track only a small window in the back. Reproject surrounding frames into F030.
    a = neighbors[3]
    s = a.shape[1] / 1206
    mask = np.zeros_like(a)
    mask[round(307 * s) : round(365 * s), round(491 * s) : round(605 * s)] = 255
    p = cv.goodFeaturesToTrack(a, 150, 0.01, 5, mask=mask)
    ds = []
    for j, b in enumerate(neighbors):
        if j == 3:
            continue
        q, st, _ = cv.calcOpticalFlowPyrLK(a, b, p, None, winSize=(21, 21))
        sel = st.ravel() == 1
        M, inl = cv.estimateAffinePartial2D(q[sel], p[sel], ransacReprojThreshold=1.5)
        if M is None or inl.sum() < 15:
            raise ValueError("Not enough torso tracks")
        ds.append(cv.absdiff(a, cv.warpAffine(b, M, a.shape[::-1])))
    return np.median(ds, axis=0).astype("uint8")
