"""Compare three native-speed timelines from their first decoded picture."""

import argparse
import json
import subprocess

import cv2 as cv
import numpy as np
from compare_edges import V3, V4, residual
from reference import OUT, VIDEO

FILES = (VIDEO, V3, V4)
NAMES = ("ORIGINAL", "V3 LOOP", "V4")
DARK = (28, 20, 14)
WHITE = (228, 221, 210)
MINT = (182, 226, 96)
MUTED = (182, 162, 143)
KEYS = (0, 28, 54, 70, 84, 113, 155)
# Align the same 240-unit width across clips. The comparison ends with the source.
COMMON = 844


def label(img, text, x, y, color=WHITE, size=0.68, bold=1):
    cv.putText(img, text, (x, y), cv.FONT_HERSHEY_SIMPLEX, size, color, bold, cv.LINE_AA)


def header():
    strip = np.full((80, 1920, 3), DARK, np.uint8)
    texture = np.full((500, 1452, 3), DARK, np.uint8)
    for k, (movie, title) in enumerate(zip(FILES, NAMES)):
        color = MINT if k == 2 else WHITE
        x = k * 640 + 20
        label(strip, title, x, 50, color, 0.93, 2)
        label(strip, ["2.81 s / STRIDE", "3.00 s / STRIDE", "3.00 s / STRIDE"][k], x + 238, 48, MUTED, 0.61)
        cap = cv.VideoCapture(str(movie))
        ok, im = cap.read()
        assert ok
        cap.release()
        if movie == V4:
            assert cv.imwrite(str(OUT / "pause.png"), im)
        aligned = (
            cv.resize(im[148:924], (1680, 1080), interpolation=cv.INTER_LANCZOS4)
            if k == 0
            else im[:, 120:1800]
        )
        x = k * 480 + 18
        label(texture, title, x, 41, color, 0.80, 2)
        texture[62:482, x : x + 456] = aligned[176:596, 258:714]
    assert cv.imwrite(str(OUT / "texture-comparison.png"), texture)
    assert cv.imwrite(str(OUT / "comparison-header.png"), strip)


def encoder(dest, n):
    args = ["ffmpeg", "-v", "error", "-xerror", "-n"]
    filters = []
    for k, path in enumerate(FILES):
        args.extend(["-threads", "2", "-i", str(path)])
        crop = "1206:776:0:148" if k == 0 else "1680:1080:120:0"
        limits = "pc" if k == 0 else "tv"
        filters.append(
            f"[{k}:v]setpts=N/(60*TB),crop={crop},scale=616:396:flags=lanczos:in_range={limits}:out_range=tv:out_color_matrix=bt709,format=yuv420p,setsar=1,pad=640:396:12:0:color=0x0e141c[s{k}]"
        )
    args.extend(
        [
            "-f",
            "rawvideo",
            "-pix_fmt",
            "gray",
            "-s",
            "1920x396",
            "-r",
            "60",
            "-i",
            "-",
            "-i",
            str(OUT / "comparison-header.png"),
            "-i",
            str(OUT / "comparison-divider.png"),
        ]
    )
    filters.extend(
        [
            "[s0][s1][s2]hstack=inputs=3:shortest=1[top]",
            "[3:v]scale=in_range=pc:out_range=tv,format=yuv420p,setsar=1[gray]",
            "[top]pad=1920:544:0:80:color=0x0e141c[back]",
            "[back][4:v]overlay=0:0:eof_action=repeat[head]",
            "[head][5:v]overlay=0:476:eof_action=repeat[full]",
            "[full][gray]vstack=inputs=2:shortest=1,pad=1920:952:0:0:color=0x0e141c,format=yuv420p[out]",
        ]
    )
    args.extend(
        [
            "-filter_complex",
            ";".join(filters),
            "-map",
            "[out]",
            "-frames:v",
            str(n),
            "-an",
            "-colorspace",
            "bt709",
            "-color_range",
            "tv",
            "-c:v",
            "libx264",
            "-crf",
            "16",
            "-threads",
            "4",
            "-preset",
            "fast",
            "-movflags",
            "+faststart",
            str(dest),
        ]
    )
    return subprocess.Popen(args, stdin=subprocess.PIPE)


def stride(frames, expected):
    data = np.float32(frames).reshape(len(frames), -1)
    data -= data.mean(axis=1, keepdims=True)
    data /= np.linalg.norm(data, axis=1, keepdims=True)
    periods = []
    for cycles in range(1, 5):
        delays = np.arange(round(expected * cycles) - 6, round(expected * cycles) + 7)
        values = np.array([(data[d:] * data[:-d]).sum(axis=1).mean() for d in delays])
        k = values.argmax()
        assert 0 < k < len(values) - 1
        left, best, right = values[k - 1 : k + 2]
        periods.append(round(float(delays[k] + 0.5 * (left - right) / (left - 2 * best + right)) / cycles, 4))
    return periods


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--preview", action="store_true", help="Encode just the first second for a layout check.")
    args = ap.parse_args()
    cv.setNumThreads(2)
    n = 60 if args.preview else COMMON
    dest = OUT / ("preview-layout.mp4" if args.preview else "comparison.mp4")
    if dest.exists():
        ap.error("Keep the existing comparison. Choose an unused location.")
    OUT.mkdir(parents=True, exist_ok=True)
    header()
    divider = np.full((68, 1920, 3), DARK, np.uint8)
    label(divider, "MOTION AFTER BACKGROUND ALIGNMENT", 20, 42, WHITE, 0.74)
    label(divider, "60 FPS     /     SAME SCALE     /     NATIVE SPEED", 1260, 42, MUTED, 0.66)
    assert cv.imwrite(str(OUT / "comparison-divider.png"), divider)
    board = np.full((90 + len(KEYS) * 322, 1570, 3), DARK, np.uint8)
    for j, title in enumerate(NAMES):
        label(board, title, 98 + j * 490, 50, MINT if j == 2 else WHITE, 0.89, 2)
    streams = [cv.VideoCapture(str(p)) for p in FILES]
    prev = [None] * 3
    speeds = [[], [], []]
    frames = [[], [], []]
    assert all(v.isOpened() and v.get(cv.CAP_PROP_FPS) == 60 for v in streams)
    with encoder(dest, n) as proc:
        # Pair i and i+1. The last picture reuses its incoming difference.
        bottom = np.full((396, 1920), 17, np.uint8)
        for i in range(n):
            for j, cap in enumerate(streams):
                ok, frame = cap.read()
                assert ok
                gray = cv.cvtColor(frame, cv.COLOR_BGR2GRAY)
                if i > 0:
                    if i % 10 == 1:
                        loc = cv.matchTemplate(gray[5:49], prev[j][5:49, 40:-40], cv.TM_CCOEFF_NORMED)
                        speeds[j].append(cv.minMaxLoc(loc)[3][0] - 40)
                    dx = 9 if j == 0 else 12
                    err = residual(prev[j], gray, 9 if j == 0 else 10128 / 900)
                    # Preserve equal field of view. Pad the unobserved source edge with zero.
                    crop = (
                        cv.copyMakeBorder(err[148:924], 0, 0, 0, dx + 1, cv.BORDER_CONSTANT)
                        if j == 0
                        else err[:, 120:1800]
                    )
                    L = 9 if j == 0 else 13
                    diff = cv.blur(crop, (L, L))
                    small = cv.resize(diff, (120, 77), interpolation=cv.INTER_AREA)
                    frames[j].append(cv.GaussianBlur(small, (5, 5), 1))
                    x = 640 * j + 12
                    tile = cv.resize(
                        cv.convertScaleAbs(diff, alpha=4), (616, 396), interpolation=cv.INTER_AREA
                    )
                    bottom[:, x : x + 616] = tile
                    if i - 1 in KEYS:
                        y = 76 + KEYS.index(i - 1) * 322
                        x0 = 98 + j * 490
                        if not j:
                            label(board, f"F{i - 1:03}", 12, y + 157, MUTED, 0.65)
                        panel = cv.resize(tile, (476, 306), interpolation=cv.INTER_AREA)
                        board[y : y + 306, x0 : x0 + 476] = cv.cvtColor(panel, cv.COLOR_GRAY2BGR)
                prev[j] = gray
            if i:
                proc.stdin.write(bottom.tobytes())
        proc.stdin.write(bottom.tobytes())
        proc.stdin.close()
        if proc.wait():
            raise RuntimeError("Comparison encode failed")
    for cap in streams:
        cap.release()
    if not args.preview:
        result = {
            name: {
                "common_frames": n,
                "median_dx": float(np.median(speeds[j])),
                "periods": stride(frames[j], 168.8 if not j else 180),
            }
            for j, name in enumerate(NAMES)
        }
        print(result)
        (OUT / "comparison.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
        assert cv.imwrite(str(OUT / "motion-comparison.png"), board)


if __name__ == "__main__":
    main()
