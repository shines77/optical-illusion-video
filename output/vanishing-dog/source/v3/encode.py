"""Encode a fixed-duration clip with the reference stride period."""

import argparse
import shutil
import subprocess
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import cv2
from dog import STRIDE
from loop import LOOP_SPEED, LoopScene, phase
from render import FPS, SCROLL, H, Scene, W


def init_worker(seed, count, stride, scroll, profile, closed):
    global scene, step, loop_frames
    cv2.setNumThreads(1)
    loop_frames = count if closed else None
    scene = (LoopScene if closed else Scene)(seed, count, scroll=scroll, profile=profile)
    step = stride


def render_frame(i):
    return scene.render(i, phase(i, loop_frames, 5) if loop_frames else (i / step) % 1)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("output", type=Path)
    ap.add_argument("--seed", type=int, default=77)
    ap.add_argument("--frames", type=int, default=900)
    ap.add_argument("--stride", type=float, default=STRIDE, help="frames per stride")
    ap.add_argument("--crf", type=int, default=16)
    ap.add_argument("--scroll", type=float, default=SCROLL, help="background speed in pixels per frame")
    ap.add_argument("--profile", choices=("study", "final"), default="final")
    ap.add_argument(
        "--loop",
        action="store_true",
        help="Five seamless strides in 900 frames, with matching background speed",
    )
    args = ap.parse_args()
    if args.loop:
        if args.frames != 900 or args.stride != STRIDE or args.scroll != SCROLL or args.profile != "final":
            ap.error("--loop sets its own stride, background and duration. Use default options.")
        args.stride = 180
        args.scroll = LOOP_SPEED
    count = args.frames
    if count < 1 or args.stride < 1 or args.scroll <= 0:
        ap.error("Use a positive duration, stride and speed.")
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
        ProcessPoolExecutor(
            4,
            initializer=init_worker,
            initargs=(args.seed, count, args.stride, args.scroll, args.profile, args.loop),
        ) as pool,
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
