"""Estimate background translation from a frame pair, then reveal relative motion."""

import argparse
from pathlib import Path

import cv2
import numpy as np


def analyze(a, b):
    h, w = a.shape
    margin = min(40, w // 8, h // 8)
    strip = h // 9
    candidates = []
    for y in (margin, h - margin - strip):
        template = a[y : y + strip, margin:-margin]
        scores = cv2.matchTemplate(b[y - margin : y + strip + margin], template, cv2.TM_CCOEFF_NORMED)
        _, score, _, (x0, y0) = cv2.minMaxLoc(scores)
        candidates.append((score, x0 - margin, y0 - margin))
    score, dx, dy = max(candidates)
    shifted = np.roll(a, (dy, dx), axis=(0, 1))
    error = cv2.absdiff(shifted, b)
    if dx > 0:
        error[:, :dx] = 0
    if dx < 0:
        error[:, dx:] = 0
    if dy > 0:
        error[:dy] = 0
    if dy < 0:
        error[dy:] = 0
    return dx, dy, score, cv2.convertScaleAbs(cv2.blur(error, (13, 13)), alpha=4)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("video", type=Path)
    ap.add_argument("--frame", type=int, default=0, help="zero-based frame index")
    ap.add_argument("--diagnostic", type=Path, help="optional motion-only PNG")
    args = ap.parse_args()
    cap = cv2.VideoCapture(str(args.video))
    if not cap.isOpened() or args.frame < 0:
        ap.error("Expected readable video and a nonnegative frame index")
    if args.frame:
        cap.set(cv2.CAP_PROP_POS_FRAMES, args.frame)
    frames = []
    for _ in range(2):
        ok, frame = cap.read()
        if not ok:
            ap.error("Need two consecutive frames at this index")
        frames.append(cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY))
    cap.release()
    dx, dy, score, residual = analyze(*frames)
    print(f"Background ({dx:+d}, {dy:+d}) px/frame, correlation {score:.3f}")
    if args.diagnostic:
        if args.diagnostic.exists() or args.diagnostic.suffix.lower() != ".png":
            ap.error("Choose an unused .png path for the diagnostic")
        args.diagnostic.parent.mkdir(parents=True, exist_ok=True)
        args.diagnostic.write_bytes(cv2.imencode(".png", residual)[1].tobytes())


if __name__ == "__main__":
    main()
