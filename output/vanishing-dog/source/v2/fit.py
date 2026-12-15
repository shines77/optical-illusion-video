"""Fit small periodic swing offsets to measured motion, preserving stance, IK and limb lengths."""

import cv2 as cv
import numpy as np
from dog import BODY, TRACKS, _file, chain, sample
from reference import OUT

UNITS = np.array([4.0, 4.0, 0.12, 0.19])
N = 32
NAMES = list(TRACKS)
ROI = 214


def leg(name, t, corr):
    body = sample(BODY, t)
    base = body[:2] if name.endswith("hind") else body[2:4]
    p = chain(name, t, base, corr * UNITS)
    points = np.rint(p * 2 - [0, ROI]).astype("i")
    a = np.zeros((136, 480), np.uint8)
    widths = [27, 16, 10, 9] if name.endswith("fore") else [35, 17, 11, 9]
    for u, v, r in zip(points[:-1], points[1:], widths):
        cv.line(a, u, v, 1, 2 * r)
    return a, p


def fit():
    cv.setNumThreads(1)
    ref = np.load(OUT / "dog-motion.npz")["residual"]
    truth = []
    for i in range(N):
        a = cv.GaussianBlur(ref[round(i * len(ref) / N)], (9, 9), 2)[ROI:350]
        score = np.clip((a.astype("f") - 15) / 11, -1, 1)
        score[:46] *= np.linspace(0.12, 1, 46)[:, None]
        truth.append(score)
    params = np.zeros((4, N, 4))
    layers = [[leg(k, i * 16 / N, np.zeros(4)) for i in range(N)] for k in NAMES]
    for step in [1, 1, 0.65, 0.45, 0.3]:
        for i in range(N):
            for l, k in enumerate(NAMES):
                other = [layers[j][i] for j in range(4) if j != l]
                free = 1 - np.maximum.reduce([a for a, _ in other])
                weights = truth[i] * free
                before, after = params[l, [(i - 1) % N, (i + 1) % N]]
                mid = (before + after) / 2

                def evaluate(z, k=k, i=i, mid=mid, other=other, weights=weights):
                    m, p = leg(k, i * 16 / N, z)
                    cost = 22 * np.dot(z, z) + 36 * np.dot(z - mid, z - mid)
                    cost += sum(10 * max(0, 11 - np.linalg.norm(p[-1] - pos[-1])) ** 2 for _, pos in other)
                    return cv.mean(weights, mask=m)[0] * cv.countNonZero(m) - cost, (m, p)

                z = params[l, i].copy()
                best, layer = evaluate(z)
                for d in range(4):
                    for sign in (-1, 1):
                        u = z.copy()
                        u[d] += sign * step
                        if abs(u[d]) > 2.3:
                            continue
                        score, res = evaluate(u)
                        if score > best:
                            best, layer, z = score, res, u
                params[l, i] = z
                layers[l][i] = layer
    for _ in range(2):
        params = 0.56 * params + 0.22 * (np.roll(params, 1, axis=1) + np.roll(params, -1, axis=1))
    np.savez(_file, **{k: params[j] * UNITS for j, k in enumerate(NAMES)})


if __name__ == "__main__":
    fit()
