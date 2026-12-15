"""Render a versioned camera preset from the uncompressed v5 animation layers."""

import argparse
import json
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import cv2
import numpy as np


def expanded_strip(r, period, height, seed):
    # Generate one taller field, with v5's density and overlapping tile edges.
    # Use a separate RNG so the foreground maps retain their exact v5 samples.
    sky = r.Field(np.random.default_rng(seed), (6400, height // 2 + 20))
    xy = sky.center + [6400, height // 2]
    xy[:, 0] = (xy[:, 0] + 20) % 12800 - 20
    keep = xy[:, 0] < period - 20
    xy, axis, ink = xy[keep], sky.axis[keep], sky.color[keep]
    strip = np.empty((height, period, 3), np.uint8)
    pad = 48
    for x in range(0, period, 1024):
        width = min(1024, period - x)
        local = xy.copy()
        local[:, 0] = (local[:, 0] - x + pad) % period
        select = local[:, 0] < width + 2 * pad
        tile = r.paint(local[select], axis[select], ink[select], width + 2 * pad, height)
        strip[:, x:x + width] = tile[:, pad:pad + width]
    return np.concatenate((strip, strip[:, :r.W + 4]), axis=1)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("preset", type=Path, help="output/<title>/source/vN/camera.json")
    parser.add_argument("--output", type=Path, help="Use an unused path for a rebuild.")
    args = parser.parse_args()
    preset = args.preset.resolve()
    cfg = json.loads(preset.read_text(encoding="utf-8"))
    project = preset.parents[2]
    dest = args.output or project / f"{project.name}-{preset.parent.name}.mp4"
    if dest.exists():
        parser.error("Movie already exists. Choose a fresh --output path.")
    dest.parent.mkdir(parents=True, exist_ok=True)
    sys.path.insert(0, str(project.parent / cfg["base"] / "source" / "v5"))
    import render as r

    cv2.setNumThreads(1)
    scene = r.Scene(seed=cfg["seed"])
    w, h = cfg["size"]
    square = cfg.get("square")
    if square:
        side, left, top = square["side"], square["left"], square["top_pad"]
        if not (w == h and 0 <= left <= r.W - side and 0 <= top <= side - r.H):
            parser.error("Invalid square camera.")
        scene.strip = expanded_strip(r, scene.period, side, cfg["seed"])
    elif w * r.H != h * r.W:
        parser.error("The native camera requires a 16:9 output.")

    def compose(index, layer):
        image = scene.background(index)
        native = image[top:top + r.H] if square else image
        # resolve indexes the flat 1920-wide canvas. Crop only after compositing.
        r.resolve(native, layer, r.SCALE)
        if square:
            image = image[:, left:left + side]
        return cv2.resize(image, (w, h), interpolation=cv2.INTER_LANCZOS4)

    if not np.array_equal(compose(0, scene.layer(0)), compose(r.FRAMES, scene.layer(r.FRAMES))):
        raise ValueError("Unclosed animation")
    cmd = [
        "ffmpeg", "-v", "error", "-n", "-f", "rawvideo", "-pix_fmt", "bgr24",
        "-s", f"{w}x{h}", "-r", str(r.FPS), "-i", "-", "-an",
        "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,setsar=1",
        "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
        "-c:v", "libx264", "-threads", "6", "-preset", "fast", "-crf", str(cfg["crf"]),
        "-g", str(r.STRIDE), "-keyint_min", str(r.STRIDE), "-sc_threshold", "0",
        "-movflags", "+faststart", str(dest),
    ]
    # Cache only the foreground for one stride. The background spans all 900 frames.
    with (
        tempfile.TemporaryDirectory(prefix=f"{project.name}-stride-") as tmp,
        ThreadPoolExecutor(max_workers=3) as pool,
        subprocess.Popen(cmd, stdin=subprocess.PIPE) as enc,
    ):
        def frame(i):
            path = Path(tmp) / f"{i % r.STRIDE}.npz"
            if i < r.STRIDE:
                data = scene.layer(i)
                np.savez(path, *data)
            else:
                with np.load(path) as cache:
                    data = [cache[f"arr_{j}"] for j in range(3)]
            return compose(i, data)

        pending = {}
        try:
            for i in range(r.FRAMES):
                while len(pending) < 5 and i + len(pending) < r.FRAMES:
                    k = i + len(pending)
                    pending[k] = pool.submit(frame, k)
                enc.stdin.write(pending.pop(i).result())
                if (i + 1) % r.STRIDE == 0:
                    print(f"{dest.name} {i + 1}/{r.FRAMES}", flush=True)
        finally:
            enc.stdin.close()
        if enc.wait():
            raise RuntimeError("Encoding failed")


if __name__ == "__main__":
    main()
