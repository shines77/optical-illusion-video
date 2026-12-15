"""Sunlit Paws — a bouncing C major waltz, ten bars in 15 seconds."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from soundtrack import Band, export

# Bass, plucked chord, six eighth-note slots. A zero leaves room for an answer.
BARS = [
    (36, [55, 60, 64, 67], [76, 79, 84, 0, 79, 76]),
    (35, [55, 59, 62, 67], [74, 0, 71, 74, 79, 0]),
    (33, [57, 60, 64, 69], [72, 76, 81, 0, 79, 76]),
    (40, [55, 59, 64, 67], [71, 74, 76, 0, 0, 0]),
    (41, [57, 60, 65, 69], [77, 81, 84, 0, 81, 79]),
    (40, [55, 60, 64, 67], [76, 0, 72, 74, 76, 0]),
    (38, [57, 60, 62, 65], [74, 77, 81, 84, 0, 81]),
    (31, [55, 59, 62, 65], [79, 0, 77, 74, 71, 0]),
    (41, [57, 60, 64, 65], [72, 76, 77, 81, 84, 0]),
    (31, [55, 59, 62, 65], [83, 79, 74, 0, 71, 74]),
]


def score():
    b = Band(120, 733)
    for i, (bass, chord, notes) in enumerate(BARS):
        bar = i * 3
        b.hit("kick", bar, .59)
        b.hit("snap", bar + 1.015, .23, .12)
        b.hit("snap", bar + 2.012, .15, -.12)
        b.play("bass", bar, bass, .68, .50, wet=.025)
        b.play("bass", bar + 1.54, bass + 12, .29, .26, wet=.025)
        b.play("bass", bar + 2, bass + 7, .41, .32, wet=.025)
        for j in range(6):
            hit = bar + j * .5 + (j % 2) * .055
            b.hit("shaker", hit, .064 if j % 2 else .035, .38 if j % 2 else -.28)
            if notes[j]:
                length = .72 if j < 5 and not notes[j + 1] else .36
                b.play("marimba", hit, notes[j], length, .47 if j % 2 == 0 else .33, -.09, .25)
                if j == 2 or i == 8 and j == 4:
                    b.play("bell", hit, notes[j] + 12, .64, .102, .24, .29)
        for j, strength in [(0, .088), (1, .16), (1.56, .058), (2, .14)]:
            for k, key in enumerate(chord):
                b.play("pluck", bar + j + k * .015, key, .32, strength, -.44 + k * .12)
        if i in (1, 3, 5, 7, 9):
            for start, key, length in {
                1: [(1.55, 74, .36), (2, 79, .78)],
                3: [(1, 76, .40), (1.55, 79, .36), (2, 83, .44), (2.55, 81, .33)],
                5: [(1, 72, .48), (1.55, 74, .36), (2, 76, .8)],
                7: [(0, 79, .78), (1, 77, .36), (1.55, 74, .37), (2, 71, .63)],
                9: [(0, 83, .36), (.55, 79, .32), (1, 74, .74)],
            }[i]:
                b.play("whistle", bar + start, key, length, .205, .17, .31)
        if i in (3, 9):
            b.hit("kick", bar + 2.56, .31)
    # Paw contacts from v5's TRACKS in sixteenths of a three-second stride.
    for stride in range(5):
        for phase, side in [(1.15, -.23), (2.35, .23), (8.9, -.2), (9.95, .2)]:
            b.hit("wood", stride * 6 + phase * 6 / 16, .172, side)
    return b


if __name__ == "__main__":
    export(__file__, score())
