"""Compare decoded clips at matched phases. Never compare raw pixel speeds without scale."""

import json
import subprocess

import cv2 as cv
import numpy as np
from dog import STRIDE, pose
from reference import OUT, ROOT, VIDEO
from render import SCROLL, Scene

MOVIE = ROOT / "vanishing-dog-v1.mp4"
KEYS = [0, 30, 60, 90, 120, 150]


def inspect(path, dx, period, ours):
    cap = cv.VideoCapture(str(path))
    assert cap.isOpened()
    n = 900 if ours else 844  # Counts verified by full decoding, ignoring audio duration.
    which = {round(k * period / 180): k for k in KEYS}
    panels = {}
    samples = []
    offsets = []
    seam = []
    prev = first = None
    repeated = []
    for i in range(n):
        ok, frame = cap.read()
        assert ok
        g = cv.cvtColor(frame, cv.COLOR_BGR2GRAY)
        if i == 0:
            first = g
            if ours:
                cv.imwrite(str(OUT / "pause.png"), frame)
        if i > 0 and (i <= 181 or i % 45 == 0 or i == n - 1):
            roi = prev[20:78, 40:-40]
            m = cv.matchTemplate(g[20:78], roi, cv.TM_CCOEFF_NORMED)
            _, score, _, (x, _) = cv.minMaxLoc(m)
            offsets.append((40 - x, score))
            err = cv.absdiff(prev[:, dx:], g[:, :-dx])
            if ours:
                seam.append(float(err.mean()))
                if i % STRIDE == 0:
                    repeated.append(float(err.mean()))
                if i % 5 == 1:
                    labels, _ = pose(((i - 1) % STRIDE) / STRIDE)
                    obj = cv.erode((labels[:, :-dx] > 0).astype("uint8"), np.ones((21, 21), "uint8")).astype(
                        bool
                    )
                    sky = prev[:80, :-dx]
                    samples.append([prev[:, :-dx][obj].mean(), sky.mean(), err[obj].mean(), err[:80].mean()])
            if i - 1 in which:
                # Equal coordinates in the 240 x 220 space used to trace the source.
                diff = cv.blur(err, (13, 13) if ours else (9, 9))
                crop = diff[73:1053, 120:1800] if ours else diff[201:905, :]
                panels[which[i - 1]] = cv.resize(
                    cv.convertScaleAbs(crop, alpha=4), (600, 350), interpolation=cv.INTER_AREA
                )
        prev = g
    cap.release()
    metadata = {
        "frames": n,
        "mean_luma_first": float(first.mean()),
        "std_luma_first": float(first.std()),
        "pairs": len(offsets),
        "median_background_dx": -float(np.median(np.array(offsets)[:, 0])),
        "median_background_correlation": float(np.median(np.array(offsets)[:, 1])),
    }
    if ours:
        metadata["internal_stride_seams"] = repeated
        metadata.update(
            dict(
                zip(
                    ["body_luma", "sky_luma", "body_residual", "sky_residual"],
                    np.mean(samples, axis=0).tolist(),
                )
            )
        )
        metadata["loop_pair_residual"] = float(cv.absdiff(prev[:, dx:], first[:, :-dx]).mean())
        metadata["ordinary_pair_residual_percentiles_05_50_95"] = np.percentile(seam, [5, 50, 95]).tolist()
        scene = Scene(77, 900)
        assert np.array_equal(scene.render(0, 0), scene.render(900, 0))
        metadata["loop_pose_and_background_match"] = True
    return panels, metadata


def label(board, t, x, y, color=(220, 214, 202), scale=0.73):
    cv.putText(board, t, (x, y), cv.FONT_HERSHEY_SIMPLEX, scale, color, 1, cv.LINE_AA)


def main():
    cv.setNumThreads(2)
    a, stat_a = inspect(VIDEO, 9, 168.75, False)
    b, stat_b = inspect(MOVIE, SCROLL, 180, True)
    board = np.full((2350, 1270, 3), (28, 20, 14), np.uint8)
    label(board, "RUNNING DOG    /    MOTION AFTER BACKGROUND ALIGNMENT", 24, 42, scale=0.9)
    label(board, "ORIGINAL    /    2.81 s per stride", 24, 90)
    label(board, "V1    /    3.00 s per stride", 646, 90, (175, 225, 87))
    for i, key in enumerate(KEYS):
        y = 115 + i * 370
        for j, p in enumerate((a, b)):
            x = 24 + j * 622
            tile = board[y : y + 350, x : x + 600]
            tile[:] = cv.cvtColor(p[key], cv.COLOR_GRAY2BGR)
            label(tile, f"{i + 1:02d}", 12, 30, (185, 173, 157), 0.6)
    cv.imwrite(str(OUT / "motion-comparison.png"), board)
    cv.imwrite(str(OUT / "comparison-small.jpg"), cv.resize(board, (635, 1175), interpolation=cv.INTER_AREA))
    stats = json.dumps({"original": stat_a, "v1": stat_b}, indent=2)
    print(stats, flush=True)
    (OUT / "comparison.json").write_text(stats, encoding="utf-8")
    # Preserve both native 60 fps timelines. The two gaits drift apart naturally.
    filters = (
        "[0:v]scale=832:764:flags=lanczos,pad=960:764:64:0:color=0x0e141c,setsar=1[ref];"
        "[1:v]scale=960:540:flags=lanczos,pad=960:764:0:112:color=0x0e141c,setsar=1[dog];"
        "[ref][dog]hstack=inputs=2:shortest=1,pad=1920:864:0:100:color=0x0e141c[body];"
        "[body][2:v]overlay=0:0:eof_action=repeat,format=yuv420p"
    )
    top = np.full((100, 1920, 3), (28, 20, 14), np.uint8)
    label(top, "ORIGINAL     /     2.81 s", 64, 64, scale=1.05)
    label(top, "DOG V1     /     3.00 s", 1020, 64, (175, 225, 87), 1.05)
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
