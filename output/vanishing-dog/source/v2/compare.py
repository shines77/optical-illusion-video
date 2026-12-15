"""Compare decoded clips at matched phases. Never compare raw pixel speeds without scale."""

import json
import subprocess

import cv2 as cv
import numpy as np
from dog import STRIDE
from reference import OUT, ROOT, VIDEO
from render import SCROLL

MOVIE = ROOT / "vanishing-dog-v2.mp4"
KEYS = [0, 28, 56, 84, 113, 155]


def inspect(path, dx, n):
    cap = cv.VideoCapture(str(path))
    assert cap.isOpened()
    offsets, frames, panels = [], [], {}
    prev = None
    for i in range(n):
        ok, frame = cap.read()
        assert ok
        g = cv.cvtColor(frame, cv.COLOR_BGR2GRAY)
        if i == 0 and path == MOVIE:
            cv.imwrite(str(OUT / "pause.png"), frame)
        if i > 0:
            if i % 5 == 1:
                roi = prev[5:49, 40:-40]
                m = cv.matchTemplate(g[5:49], roi, cv.TM_CCOEFF_NORMED)
                _, score, _, (x, _) = cv.minMaxLoc(m)
                offsets.append((40 - x, score))
            err = cv.absdiff(prev[:, dx:], g[:, :-dx])
            crop = err[148:924, :] if path == VIDEO else err[:, 120:1800]
            small = cv.resize(crop, (120, 77), interpolation=cv.INTER_AREA)
            frames.append(cv.GaussianBlur(small, (5, 5), 1))
            if i - 1 in KEYS:
                size = 9 if path == VIDEO else 13
                diff = cv.blur(crop, (size, size))
                panels[i - 1] = cv.resize(
                    cv.convertScaleAbs(diff, alpha=4), (600, 386), interpolation=cv.INTER_AREA
                )
        prev = g
    assert not cap.read()[0]
    cap.release()
    metadata = {
        "frames": n,
        "pairs": len(offsets),
        "median_background_dx": -float(np.median(np.array(offsets)[:, 0])),
        "median_background_correlation": float(np.median(np.array(offsets)[:, 1])),
    }

    data = np.array(frames, dtype="f").reshape(len(frames), -1)
    data -= data.mean(axis=1, keepdims=True)
    data /= np.linalg.norm(data, axis=1, keepdims=True)
    samples = []
    for k in range(1, 5):
        delays = np.arange(169 * k - 7, 169 * k + 8)
        values = np.array([(data[d:] * data[:-d]).sum(axis=1).mean() for d in delays])
        p = values.argmax()
        l, c, r = values[p - 1 : p + 2]
        lag = float(delays[p] + 0.5 * (l - r) / (l - 2 * c + r))
        samples.append({"cycles": k, "delay": lag, "period": lag / k, "correlation": float(c)})
    metadata["stride_estimates"] = samples
    return panels, metadata


def label(board, t, x, y, color=(220, 214, 202), scale=0.73):
    cv.putText(board, t, (x, y), cv.FONT_HERSHEY_SIMPLEX, scale, color, 1, cv.LINE_AA)


def main():
    cv.setNumThreads(2)
    strip = np.full((490, 1344, 3), (28, 20, 14), np.uint8)
    for j, (path, name) in enumerate(
        [(VIDEO, "ORIGINAL"), (ROOT / "vanishing-dog-v1.mp4", "V1"), (MOVIE, "V2")]
    ):
        cap = cv.VideoCapture(str(path))
        ok, f = cap.read()
        assert ok
        cap.release()
        if not j:
            f = cv.resize(f[148:924], (1680, 1080), interpolation=cv.INTER_LANCZOS4)
        else:
            f = f[:, 120:1800]
        x = 16 + 448 * j
        strip[58:474, x : x + 416] = f[332:748, 632:1048]
        label(strip, name, x, 37, (175, 225, 87) if j == 2 else (220, 214, 202))
    cv.imwrite(str(OUT / "texture-comparison.png"), strip)
    a, stat_a = inspect(VIDEO, 9, 844)
    b, stat_b = inspect(MOVIE, int(SCROLL), 900)
    board = np.full((2560, 1270, 3), (28, 20, 14), np.uint8)
    label(board, "RUNNING DOG    /    MOTION AFTER BACKGROUND ALIGNMENT", 24, 42, scale=0.9)
    label(board, "ORIGINAL    /    2.81 s per stride", 24, 90)
    label(board, "V2    /    2.81 s per stride", 646, 90, (175, 225, 87))
    for i, key in enumerate(KEYS):
        y = 115 + i * 403
        for j, p in enumerate((a, b)):
            x = 24 + j * 622
            tile = board[y : y + 386, x : x + 600]
            tile[:] = cv.cvtColor(p[key], cv.COLOR_GRAY2BGR)
            label(tile, f"F{key:03d}", 12, 30, (185, 173, 157), 0.6)
    cv.imwrite(str(OUT / "motion-comparison.png"), board)
    cv.imwrite(str(OUT / "comparison-small.jpg"), cv.resize(board, (635, 1280), interpolation=cv.INTER_AREA))
    stats = json.dumps({"original": stat_a, "v2": stat_b, "target_stride": STRIDE}, indent=2)
    print(stats, flush=True)
    (OUT / "comparison.json").write_text(stats, encoding="utf-8")
    parallel()


def parallel():
    # Preserve both native 60 fps timelines. Crop only for comparison at equal subject scale.
    filters = (
        "[0:v]setpts=N/(60*TB),crop=1206:776:0:148,scale=840:540:flags=lanczos:in_range=pc:out_range=tv:out_color_matrix=bt709,format=yuv420p,pad=960:540:60:0:color=0x0e141c,setsar=1[ref];"
        "[1:v]setpts=N/(60*TB),crop=1680:1080:120:0,scale=840:540:flags=lanczos:in_range=tv:out_range=tv:out_color_matrix=bt709,format=yuv420p,pad=960:540:60:0:color=0x0e141c,setsar=1[dog];"
        "[ref][dog]hstack=inputs=2:shortest=1,pad=1920:640:0:100:color=0x0e141c[body];"
        "[body][2:v]overlay=0:0:eof_action=repeat,format=yuv420p"
    )
    top = np.full((100, 1920, 3), (28, 20, 14), np.uint8)
    label(top, "ORIGINAL     /     2.81 s", 64, 64, scale=1.05)
    label(top, "DOG V2     /     2.81 s", 1020, 64, (175, 225, 87), 1.05)
    label(top, "NATIVE SPEED      60 FPS", 1540, 61, (185, 173, 157), 0.75)
    cv.imwrite(str(OUT / "comparison-header.png"), top)
    destination = OUT / "side-by-side.mp4"
    if not destination.exists():
        subprocess.run(
            [
                "ffmpeg",
                "-v",
                "error",
                "-n",
                "-i",
                str(VIDEO),
                "-i",
                str(MOVIE),
                "-i",
                str(OUT / "comparison-header.png"),
                "-filter_complex",
                filters,
                "-an",
                "-colorspace",
                "bt709",
                "-color_range",
                "tv",
                "-frames:v",
                "844",
                "-c:v",
                "libx264",
                "-crf",
                "16",
                "-preset",
                "fast",
                "-movflags",
                "+faststart",
                str(destination),
            ],
            check=True,
        )


if __name__ == "__main__":
    main()
