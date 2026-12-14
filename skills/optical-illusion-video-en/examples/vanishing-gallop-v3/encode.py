"""Encode five three-second strides with a seamless background wrap."""

import argparse
import shutil
import subprocess
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import cv2
from render import FPS, SCROLL, H, Scene, W


def init_worker(seed, count, stride):
    global scene, step
    cv2.setNumThreads(1)
    scene = Scene(seed, count)
    step = stride


def render_frame(i):
    return scene.render(i, (i % step) / step)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("output", type=Path)
    ap.add_argument("--seed", type=int, default=77)
    ap.add_argument("--cycles", type=int, default=5)
    ap.add_argument("--stride", type=int, default=180, help="frames per stride")
    ap.add_argument("--crf", type=int, default=15)
    args = ap.parse_args()
    count = args.cycles * args.stride
    if args.cycles < 1 or args.stride < 1 or count * SCROLL < W + 40:
        ap.error("Use at least 140 total frames to cover the stage with unique strokes.")
    if args.output.exists():
        ap.error("Output already exists. Choose a new path.")
    if not shutil.which("ffmpeg"):
        ap.error("Install FFmpeg with libx264 on PATH.")
    args.output.parent.mkdir(parents=True, exist_ok=True)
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
    with (
        ProcessPoolExecutor(4, initializer=init_worker, initargs=(args.seed, count, args.stride)) as pool,
        subprocess.Popen(cmd, stdin=subprocess.PIPE) as enc,
    ):
        pending = {}
        for i in range(count):
            while len(pending) < 8 and len(pending) + i < count:
                k = i + len(pending)
                pending[k] = pool.submit(render_frame, k)
            enc.stdin.write(pending.pop(i).result())
            if (i + 1) % FPS == 0:
                print(f"{i + 1}/{count}", flush=True)
        enc.stdin.close()
        if enc.wait():
            raise RuntimeError("Encoding failed")


if __name__ == "__main__":
    main()
