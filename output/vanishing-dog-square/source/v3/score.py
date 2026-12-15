"""Neon Fetch. A syncopated vocal-synth hook over eight bars of disco house."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from dance import Dance
from soundtrack import export

# F#m7, Dmaj7, Aadd9, E. The second pass jumps to a higher response.
CHORDS = [(30, [57, 61, 64, 69]), (38, [57, 61, 66, 69]),
          (33, [59, 61, 64, 69]), (40, [56, 59, 64, 68])]
# Positions and gates in sixteenths.
HOOK = [
    [(0, 73, 2), (3, 76, 1), (4, 78, 3), (9, 73, 1), (11, 76, 2), (14, 78, 1)],
    [(0, 81, 3), (4, 78, 1), (6, 76, 2), (10, 73, 3)],
    [(0, 73, 2), (3, 76, 1), (4, 78, 3), (9, 76, 1), (11, 73, 2), (14, 71, 1)],
    [(2, 68, 2), (6, 71, 2), (9, 73, 1), (11, 71, 2), (14, 68, 1)],
    [(0, 73, 2), (3, 76, 1), (4, 78, 3), (9, 73, 1), (11, 76, 2), (14, 78, 1)],
    [(0, 81, 3), (4, 83, 1), (6, 81, 2), (10, 78, 2), (13, 76, 2)],
    [(0, 76, 3), (4, 73, 2), (7, 76, 2), (10, 81, 3), (14, 80, 1)],
    [(0, 80, 2), (3, 76, 2), (6, 71, 3), (12, 68, 1), (14, 71, 1)],
]


def score():
    b = Dance(128, 507, ceiling=.678)
    for i, phrase in enumerate(HOOK):
        bar = 4 * i
        root, chord = CHORDS[i % 4]
        for j in range(4):
            beat = bar + j
            if i != 7 or j < 2:
                b.drum("kick", beat, 1.03)
            if j % 2:
                b.drum("clap", beat + .008, .66, -.07)
            b.drum("hat", beat + .272, .082, -.39)
            b.drum("open", beat + .50, .119, .36)
            b.drum("hat", beat + .777, .06, -.28)
        for j, n, span in [(0, 0, 2.6), (3, 12, .82), (6, 0, 1.54), (8, 0, 1.4),
                           (10, 7, .8), (11, 12, 1.45), (14, 7, 1.38)]:
            b.synth("sub", bar + j / 4, root + n, span / 4, .54, bend=-2 if j == 3 else 0)
        for j in (2, 5, 7, 10, 13):
            for k, note in enumerate(chord):
                b.synth("stab", bar + j / 4 + k * .008, note, .22 if j != 10 else .39,
                        .128 if j in (2, 10) else .095, (-1)**k * .19)
        for j, key, span in phrase:
            at = bar + j / 4 + .021 * (j % 2)
            b.synth("chop", at, key, span * .213, .38, bend=-3.5 if span > 1 else 1, wet=.34)
            b.synth("arp", at, key - 12, span * .21, .22, .06, wet=.12)
        if i % 2:
            for k, note in enumerate(chord[::-1]):
                b.synth("arp", bar + 3 + k / 4, note + 12, .2, .21, .21, wet=.38)
        if i in (3, 7):
            b.drum("rise", bar + 2, .111)
            for k in range(3):
                b.drum("snare", bar + 3.25 + .25 * k, .22 + .08 * k)
        if i in (0, 4):
            b.drum("crash", bar, .108)
            b.drum("down", bar, .082)
    return b


if __name__ == "__main__":
    export(__file__, score())
