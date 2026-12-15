"""Plot the actual rig, including occluded chains, without sampling any textures."""

import argparse
from pathlib import Path

import cv2 as cv
import numpy as np
from rig_pose import pose

NEAR = (189, 222, 62)
FAR = (72, 154, 255)
CORE = (241, 234, 217)
DARK = (30, 23, 17)


def text(img, value, point, color=CORE, scale=0.7):
    cv.putText(img, value, point, cv.FONT_HERSHEY_SIMPLEX, scale, color, 1, cv.LINE_AA)


def panel(frame, stride):
    joints = {}
    labels, _ = pose(frame / stride, joints)
    tile = np.full((1080, 1920, 3), DARK, np.uint8)
    tile[labels != 0] = [73, 60, 48]
    cv.line(tile, (102, 933), (1818, 933), (90, 84, 72), 3, cv.LINE_AA)
    for name, (p, q) in joints.items():
        if name.startswith("mane"):
            continue
        tail = name.startswith("tail")
        color = NEAR if name.startswith("near") else FAR if name.startswith("far") else CORE
        start, end = tuple(np.rint(p).astype(int)), tuple(np.rint(q).astype(int))
        cv.line(tile, start, end, DARK, 18, cv.LINE_AA)
        cv.line(tile, start, end, color, 6 if tail else 9, cv.LINE_AA)
        for xy in [start, end]:
            cv.circle(tile, xy, 10 if tail else 15, color, -1, cv.LINE_AA)
            cv.circle(tile, xy, 5 if tail else 7, DARK, -1, cv.LINE_AA)
    tile = cv.resize(tile, (568, 320), interpolation=cv.INTER_AREA)
    text(tile, f"F{frame:03d}", (22, 34), CORE, 0.62)
    text(tile, f"{frame / 60:.2f} s", (22, 57), (164, 151, 139), 0.51)
    return tile


def report(stride):
    distances = {}
    ground = {}
    for frame in range(stride):
        joints = {}
        pose(frame / stride, joints)
        for name, (p, q) in joints.items():
            if not name.startswith("near"):
                continue
            distances.setdefault(name, []).append(np.linalg.norm(q - p))
            if name.endswith("hoof"):
                ground.setdefault(name, []).append(q)
    for name, values in distances.items():
        print(f"{name:22} min {min(values):5.1f}  max {max(values):5.1f} px")
    for name, positions in ground.items():
        p = np.array(positions)
        prev = np.roll(p, 1, axis=0)
        contact = (p[:, 1] >= 932.9) & (prev[:, 1] >= 932.9)
        if contact.any():
            print(f"{name} median planted horizontal dx: {np.median((p - prev)[contact, 0]):.2f} px/frame")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("output", type=Path)
    ap.add_argument("--stride", type=int, default=180)
    args = ap.parse_args()
    if args.stride < 12 or args.output.exists() or args.output.suffix.lower() != ".png":
        ap.error("Use at least 12 frames and a new PNG path.")
    board = np.full((1420, 1776, 3), (20, 15, 11), np.uint8)
    text(board, "GALLOP    /    03", (24, 53), CORE, 1.03)
    text(board, "ONE STRIDE    /    12 POSES", (371, 51), (177, 161, 139), 0.64)
    for x, color, label in [(1160, NEAR, "NEAR"), (1345, FAR, "FAR"), (1500, CORE, "SPINE + TAIL")]:
        cv.circle(board, (x, 44), 7, color, -1, cv.LINE_AA)
        text(board, label, (x + 22, 51), color, 0.64)
    for i in range(12):
        x = 20 + (i % 3) * 584
        y = 84 + (i // 3) * 333
        board[y : y + 320, x : x + 568] = panel(round(i * args.stride / 12), args.stride)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("xb") as file:
        file.write(cv.imencode(".png", board)[1].tobytes())
    report(args.stride)


if __name__ == "__main__":
    main()
