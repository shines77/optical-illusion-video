"""Encode a kinetic camouflage loop using whole, moving strokes."""

import argparse
import shutil
import subprocess
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import cv2
import numpy as np
from horse import gallop

W, H = 1920, 1080
FPS = 60
# RGB, stroke thickness, relative abundance. Dim strokes give the field depth.
INK = [
    ("162953", 6, 9),
    ("792434", 6, 5),
    ("154176", 6, 8),
    ("ac3125", 5, 6),
    ("287ab7", 5, 9),
    ("2457b8", 6, 8),
    ("e64b30", 5, 5),
    ("70b4ce", 4, 5),
    ("f6bb53", 5, 6),
    ("24468d", 6, 6),
    ("bf3431", 6, 6),
    ("2163bb", 6, 7),
    ("ffd477", 4, 4),
    ("4698cb", 4, 4),
    ("153d8b", 6, 6),
]


class Field:
    def __init__(self, rng, period, height=H):
        self.period = period
        n = int(period * (height + 40) / 102)
        self.x = rng.integers(0, period, n, dtype=np.int32)
        self.y = rng.integers(-20, height + 20, n, dtype=np.int32)
        angle = rng.uniform(0, np.pi, n)
        length = rng.uniform(6, 11, n)
        dx = np.rint(length * np.cos(angle)).astype(np.int32)
        dy = np.rint(length * np.sin(angle)).astype(np.int32)
        self.d = np.stack([np.c_[-dx, -dy], np.c_[dx, dy]], axis=1)
        self.ends = np.cumsum([k[2] for k in INK])
        self.ends = np.rint(self.ends * (n / self.ends[-1])).astype(int)

    def strokes(self, labels, shift, label):
        dx, dy = shift
        if label == 0:
            x = (self.x + dx + 20) % self.period - 20
            y = self.y
        elif label == 1:
            x = self.x + dx - 100
            y = self.y + dy[x.clip(0, W - 1)] - 80
        else:
            x = self.x + dx - 520
            y = self.y + dy - 540
        # Accept the entire stroke by its midpoint. Cutting strokes at the
        # contour would expose an outline in a single paused frame.
        visible = labels[y.clip(0, H - 1), x.clip(0, W - 1)] == label
        idx = np.flatnonzero((x < W + 20) & visible)
        lines = self.d[idx] + np.stack([x[idx], y[idx]], axis=1)[:, None, :]
        return np.split(lines, np.searchsorted(idx, self.ends[:-1]))


class Scene:
    def __init__(self, seed, frames):
        rng = np.random.default_rng(seed)
        # The background wraps exactly at the loop boundary.
        self.fields = [Field(rng, max(W + 40, frames * 10)), Field(rng, W + 200, H + 160)]
        self.fields.extend(Field(rng, 1040, 1080) for _ in range(4))

    def render(self, i, labels, offsets):
        base = np.empty((H, W, 3), np.uint8)
        base[:] = [17, 8, 5]
        shifts = {0: (-10 * i, 0), **offsets}
        layers = [field.strokes(labels, shifts[k], k) for k, field in enumerate(self.fields)]
        for (hexcolor, width, _), group in zip(INK, zip(*layers)):
            color = tuple(bytes.fromhex(hexcolor)[::-1])
            cv2.polylines(base, np.concatenate(group), False, color, width, cv2.LINE_AA)
        return cv2.GaussianBlur(base, (5, 5), 0.83)


def init_worker(seed, count, stride):
    global scene, step
    cv2.setNumThreads(1)
    scene = Scene(seed, count)
    step = stride


def render_frame(i):
    return scene.render(i, *gallop((i % step) / step))


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("output", type=Path)
    ap.add_argument("--seed", type=int, default=77)
    ap.add_argument("--cycles", type=int, default=5)
    ap.add_argument("--stride", type=int, default=169, help="frames per stride")
    ap.add_argument("--crf", type=int, default=16)
    args = ap.parse_args()
    count = args.cycles * args.stride
    if args.cycles < 1 or args.stride < 1 or count * 10 < W + 40:
        ap.error("Use at least 196 total frames to cover the stage with unique strokes.")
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
