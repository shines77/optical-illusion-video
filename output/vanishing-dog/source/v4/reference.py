"""Recover visible outline estimates from repeated, background-aligned frame pairs."""

from pathlib import Path

import cv2 as cv
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "analysis/v4"
VIDEO = ROOT.parents[1] / "examples/GPT-6.3-Astra-running-dog.mp4"


def recover():
    cap = cv.VideoCapture(str(VIDEO))
    offsets = np.zeros((169, 440, 480), np.float32)
    counts = np.zeros(169)
    prev = None
    i = 0
    while True:
        ok, f = cap.read()
        if not ok:
            break
        gray = cv.cvtColor(f, cv.COLOR_BGR2GRAY)
        if prev is not None:
            err = cv.absdiff(prev[:, 9:], gray[:, :-9])
            err = cv.resize(err, (480, 440), interpolation=cv.INTER_AREA)
            k = i - 1
            phase = round(k * 169 / 168.75) % 169
            offsets[phase] += err
            counts[phase] += 1
        i += 1
        prev = gray
    cap.release()
    assert i == 844
    return np.uint8(offsets / counts[:, None, None])


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    cv.setNumThreads(3)
    residual = recover()
    np.savez_compressed(OUT / "dog-motion.npz", residual=residual)
    panels = []
    for i in range(16):
        k = round(169 * i / 16)
        gray = cv.convertScaleAbs(cv.GaussianBlur(residual[k], (7, 7), 1.7), alpha=5)
        img = cv.cvtColor(gray, cv.COLOR_GRAY2BGR)
        for x in range(0, 480, 40):
            cv.line(img, (x, 0), (x, 439), (60, 100, 70), 1)
            cv.putText(img, str(x // 2), (x, 66), cv.FONT_HERSHEY_PLAIN, 0.9, (150, 210, 180))
        for y in range(80, 440, 40):
            cv.line(img, (0, y), (479, y), (60, 100, 70), 1)
            cv.putText(img, str(y // 2), (1, y), cv.FONT_HERSHEY_PLAIN, 0.9, (150, 210, 180))
        cv.putText(img, str(i), (441, 370), cv.FONT_HERSHEY_PLAIN, 1.4, (50, 160, 255), 2)
        panels.append(img[49:388])
    cv.imwrite(
        str(OUT / "reference-grid.png"), np.vstack([np.hstack(panels[j : j + 4]) for j in range(0, 16, 4)])
    )
