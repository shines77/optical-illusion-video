"""Skyward — ten bars of driving D major piano pop at 160 BPM."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from soundtrack import Band, export

# Bass, piano inversion, right-hand syncopations in eighth notes with ties.
BARS = [
    (38, [54, 57, 62, 66], [78, 0, 81, 83, 0, 81, 78, 76]),
    (33, [52, 57, 61, 64], [73, 0, 76, 0, 81, 0, 0, 76]),
    (35, [54, 59, 62, 66], [78, 0, 81, 83, 0, 86, 0, 83]),
    (31, [55, 59, 62, 67], [81, 79, 78, 0, 74, 0, 76, 0]),
    (38, [54, 57, 62, 66], [78, 0, 81, 83, 0, 81, 86, 0]),
    (33, [52, 57, 61, 64], [85, 0, 81, 0, 76, 0, 73, 76]),
    (31, [55, 59, 62, 67], [79, 0, 83, 0, 86, 0, 88, 86]),
    (33, [57, 61, 64, 69], [85, 0, 81, 85, 0, 88, 0, 85]),
    (35, [54, 59, 62, 66], [86, 0, 0, 83, 81, 0, 78, 0]),
    (33, [52, 57, 61, 64], [76, 0, 0, 73, 69, 0, 73, 76]),
]


def score():
    b = Band(160, 871)
    for i, (root, keys, lead) in enumerate(BARS):
        bar = i * 4
        for j in range(4):
            if i != 9 or j < 2:
                b.hit("kick", bar + j, .84 if j in (0, 2) else .61)
            if j in (1, 3):
                b.hit("snare", bar + j, .39)
                b.hit("snap", bar + j + .026, .19, .22)
            b.hit("hat", bar + j, .06, -.3)
            b.hit("open" if j == 3 or i in (6, 7) else "hat", bar + j + .50, .10, .33)
            if i in (1, 3, 5, 7, 9):
                b.hit("hat", bar + j + .75, .046, -.43)
        if i in (0, 4, 6, 8):
            b.hit("crash", bar, .10, -.36)
        if i in (3, 9):
            for j in (2.5, 3.5, 3.75):
                b.hit("tom", bar + j, .34 if j == 3.75 else .25, (j - 3) * .45)
        for j, interval, length in [(0, 0, .68), (.75, 12, .19), (1.5, 0, .4),
                                     (2, 0, .62), (2.75, 7, .22), (3, 12, .36), (3.5, 7, .38)]:
            b.play("bass", bar + j, root + interval, length, .50, wet=.025)
        for k, key in enumerate(keys):
            b.play("strings", bar, key + 12, 3.64, .086 if i < 6 else .121, (-1)**k * .68, .24)
            for j, strength in [(0, .145), (1.5, .13), (2.5, .095), (3, .112)]:
                b.play("piano", bar + j + .008 * k, key, .55, strength, -.5 + .22 * k)
        for j, key in enumerate(lead):
            if not key:
                continue
            next_hit = next((k for k in range(j + 1, 8) if lead[k]), 8)
            span = (next_hit - j) * .5
            b.play("piano", bar + j * .5, key, span * .79, .345 if j % 2 else .43, .09, .23)
            b.play("piano", bar + j * .5, key - 12, span * .70, .17, -.19, .16)
            if i in (2, 4, 6, 7, 8) and span >= 1:
                b.play("bell", bar + j * .5, key, span * .78, .12, .38, .30)
    # Touchdown times follow the four v5 leg chains, including the 2.2-key delay.
    for stride in range(5):
        for phase, pan in [(0, -.3), (2.2, .3), (9, -.3), (11.2, .3)]:
            b.hit("wood", stride * 8 + phase / 2, .20, pan)
    return b


if __name__ == "__main__":
    export(__file__, score())
