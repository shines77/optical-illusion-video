"""Check motion contrast and single-frame leakage in a rendered gallop loop."""

import argparse
from pathlib import Path

import cv2
import numpy as np
from horse import gallop


def compare(previous, current, mask):
    # Align the previous frame to the half-size background (5 px), omitting the new right edge.
    error = cv2.absdiff(previous[:, 5:], current[:, :-5])
    region = mask[:, :-5]
    foreground = cv2.mean(error, mask=region)[0]
    background = cv2.mean(error, mask=cv2.bitwise_not(region))[0]
    recovered = cv2.blur(error, (21, 21)) > 19
    intersection = np.count_nonzero(recovered & (region > 0))
    union = np.count_nonzero(recovered | (region > 0))
    return foreground, background, intersection / union


def spatial(gray, mask):
    # Compare luminance, RMS contrast, and fine detail across both regions.
    inverse = cv2.bitwise_not(mask)
    m1, s1 = cv2.meanStdDev(gray, mask=mask)
    m2, s2 = cv2.meanStdDev(gray, mask=inverse)
    high = cv2.absdiff(gray, cv2.blur(gray, (7, 7)))
    sharp = cv2.mean(high, mask=mask)[0] - cv2.mean(high, mask=inverse)[0]
    return abs(m1.item() - m2.item()), abs(s1.item() - s2.item()), abs(sharp)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("video", type=Path)
    ap.add_argument("--stride", type=int, default=48)
    ap.add_argument("--cycles", type=int, default=18)
    args = ap.parse_args()
    cv2.setNumThreads(2)
    cap = cv2.VideoCapture(str(args.video))
    if not cap.isOpened() or abs(cap.get(cv2.CAP_PROP_FPS) - 60) > 0.001:
        ap.error("Expected a readable 60 fps video")
    if args.stride < 1 or args.cycles < 1:
        ap.error("Expected positive stride and cycle counts")
    masks = [
        cv2.resize(
            np.uint8(gallop(i / args.stride)[0] > 0) * 255, (960, 540), interpolation=cv2.INTER_NEAREST
        )
        for i in range(args.stride)
    ]
    metrics = []
    first = previous = None
    count = 0
    while True:
        ok, frame = cap.read()
        if not ok:
            break
        if frame.shape[:2] != (1080, 1920):
            ap.error("Expected 1920x1080")
        gray = cv2.cvtColor(cv2.resize(frame, (960, 540), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY)
        mask = masks[count % args.stride]
        if first is None:
            first = gray
        else:
            metrics.append(compare(previous, gray, mask) + spatial(gray, mask))
        previous = gray
        count += 1
    cap.release()
    if count != args.stride * args.cycles:
        ap.error(f"Decoded {count} frames, expected {args.stride * args.cycles}")
    seam = compare(previous, first, masks[0])
    metrics.append(seam + spatial(first, masks[0]))
    print(f"{count} frames, {count / 60:.3f} s, 1920x1080 at 60 fps")
    print("Metric                        min     mean      max")
    names = [
        "motion inside",
        "motion outside",
        "motion mask IoU",
        "luma gap",
        "contrast gap",
        "fine detail gap",
    ]
    for name, values in zip(names, np.array(metrics).T):
        print(f"{name:25} {values.min():7.3f}  {values.mean():7.3f}  {values.max():7.3f}")
    print(f"Loop boundary motion mask IoU: {seam[2]:.3f}")


if __name__ == "__main__":
    main()
