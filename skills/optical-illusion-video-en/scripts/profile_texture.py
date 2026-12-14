"""Measure decoded texture scale and tones. Use the same viewing scale for comparisons."""

import argparse
import json
from pathlib import Path

import cv2 as cv
import numpy as np


def half_width(gray):
    """First lag below half autocorrelation, averaged over row and column directions."""
    field = np.float32(gray)
    field -= field.mean()
    power = float(np.mean(field * field))
    if power < 1e-6:
        return None
    prev = 1.0
    for lag in range(1, min(65, min(field.shape) // 2)):
        x = np.mean(field[:, lag:] * field[:, :-lag])
        y = np.mean(field[lag:] * field[:-lag])
        corr = float(x + y) / (2 * power)
        if corr <= 0.5:
            return lag - 1 + (prev - 0.5) / (prev - corr)
        prev = corr
    return None


def profile(path, every=30):
    cap = cv.VideoCapture(str(path))
    if not cap.isOpened():
        raise ValueError(f"Cannot open {path}")
    lags, tones, colors = [], [], []
    count = 0
    try:
        while cap.grab():
            count += 1
            if (count - 1) % every:
                continue
            ok, bgr = cap.retrieve()
            if not ok:
                raise ValueError(f"Cannot read frame {count - 1}")
            gray = cv.cvtColor(bgr, cv.COLOR_BGR2GRAY)
            h, w = gray.shape
            lag = half_width(gray)
            if lag is not None:
                lags.append(lag)
            tones.append([gray.mean(), gray.std(), *np.percentile(gray, [10, 50, 90])])
            colors.append(cv.mean(bgr)[2::-1])
    finally:
        cap.release()
    if not tones:
        raise ValueError("No decoded frames")
    return {
        "width": w,
        "height": h,
        "frames_sampled": len(tones),
        "mean_rgb": np.round(np.mean(colors, axis=0), 3).tolist(),
        "gray": dict(zip(["mean", "std", "p10", "p50", "p90"], np.round(np.mean(tones, axis=0), 3).tolist())),
        "half_width_px": round(float(np.median(lags)), 4) if lags else None,
        "valid_scale_samples": len(lags),
    }


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("video", type=Path, nargs="+")
    ap.add_argument("--every", type=int, default=30, help="sample every N frames")
    args = ap.parse_args()
    if args.every < 1:
        ap.error("--every must be positive")
    cv.setNumThreads(2)
    print(json.dumps({str(p): profile(p, args.every) for p in args.video}, indent=2))


if __name__ == "__main__":
    main()
