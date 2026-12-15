"""Measure stride period from a motion-only sequence across multiple repetitions."""

import json

import cv2 as cv
import numpy as np
from reference import OUT, VIDEO


def main():
    cv.setNumThreads(2)
    cap = cv.VideoCapture(str(VIDEO))
    frames = []
    prev = None
    while True:
        ok, f = cap.read()
        if not ok:
            break
        g = cv.cvtColor(f, cv.COLOR_BGR2GRAY)
        if prev is not None:
            m = cv.resize(cv.absdiff(prev[:, 9:], g[:, :-9]), (120, 110), interpolation=cv.INTER_AREA)
            frames.append(cv.GaussianBlur(m, (5, 5), 1)[12:94])
        prev = g
    cap.release()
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
    print(samples)
    (OUT / "timing.json").write_text(json.dumps(samples, indent=2))


if __name__ == "__main__":
    main()
