"""Encode a one-stride study or a five-stride 15-second H.264 loop."""

import argparse
import subprocess
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import cv2
import numpy as np
from dog import FRAMES, STRIDE, H, W
from render import FPS, PERIOD, Scene


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("output", type=Path)
    ap.add_argument("--seed", type=int, default=77)
    ap.add_argument("--crf", type=int, default=15)
    ap.add_argument(
        "--auto-gop", action="store_true", help="Reproduce the initial unrestricted keyframe test."
    )
    ap.add_argument("--sigma", type=float, choices=[2.0, 2.5, 2.8, 3.2], default=2.8)
    ap.add_argument("--period", type=int, choices=[10128, 9000], default=PERIOD)
    ap.add_argument("--trial", action="store_true", help="First stride only. Background wraps at 900 frames.")
    ap.add_argument("--study", action="store_true", help="Use the initial darker chisel palette and width.")
    args = ap.parse_args()
    if args.output.exists():
        ap.error("Preserve the existing movie. Choose an unused output path.")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    cv2.setNumThreads(1)
    scene = Scene(args.seed, args.period, args.sigma, args.study)
    count = STRIDE if args.trial else FRAMES
    if not np.array_equal(scene.render(0), scene.render(FRAMES)):
        raise ValueError("Open loop")
    cmd = [
        "ffmpeg",
        "-v",
        "error",
        "-n",
        "-f",
        "rawvideo",
        "-pix_fmt",
        "bgr24",
        "-s",
        f"{W}x{H}",
        "-r",
        str(FPS),
        "-i",
        "-",
        "-an",
        "-vf",
        "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p",
        "-colorspace",
        "bt709",
        "-color_primaries",
        "bt709",
        "-color_trc",
        "bt709",
        "-c:v",
        "libx264",
        "-preset",
        "fast",
        "-crf",
        str(args.crf),
        "-movflags",
        "+faststart",
        str(args.output),
    ]

    # Start each stride with an independent picture. Match the compressed
    # transition at frame zero to the four corresponding internal joins.
    if not args.auto_gop:
        cmd[-1:-1] = ["-g", str(STRIDE), "-keyint_min", str(STRIDE), "-sc_threshold", "0"]
    # Store one stride's coverage, without its background. Every repeat
    # samples the same foreground against a new region of the continuous strip.
    with (
        tempfile.TemporaryDirectory(dir=args.output.parent, prefix="stride-") as tmp,
        ThreadPoolExecutor(max_workers=3) as pool,
        subprocess.Popen(cmd, stdin=subprocess.PIPE) as enc,
    ):

        def frame(i):
            path = Path(tmp) / f"{i % STRIDE}.npz"
            if i < STRIDE:
                data = scene.layer(i)
                if not args.trial:
                    np.savez(path, *data)
            else:
                with np.load(path) as cache:
                    data = [cache[f"arr_{j}"] for j in range(3)]
            return scene.render(i, data)

        pending = {}
        try:
            for i in range(count):
                while len(pending) < 5 and i + len(pending) < count:
                    k = i + len(pending)
                    pending[k] = pool.submit(frame, k)
                enc.stdin.write(pending.pop(i).result())
                if (i + 1) % 60 == 0:
                    print(f"{i + 1}/{count}", flush=True)
        finally:
            enc.stdin.close()
        if enc.wait():
            raise RuntimeError("Encoding failed")


if __name__ == "__main__":
    main()
