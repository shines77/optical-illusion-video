"""Afterburn — a 144 BPM Eurodance refrain and a one-bar pickup."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from dance import Dance
from soundtrack import export

# Bm, G, D, A. Hold the dominant for one extra bar to turn the loop around.
HARMONY = [(35, [54, 59, 62]), (31, [55, 59, 62]), (38, [54, 57, 62]), (33, [52, 57, 61])]
# Positions and gates in eighth notes.
TOP = [
    [(0, 83, 1.4), (2, 81, .8), (3, 78, 1.6), (5, 74, .7), (6, 78, 1.7)],
    [(0, 79, 2.6), (3, 78, .75), (4, 74, 1.7), (6, 71, .7), (7, 74, .7)],
    [(0, 81, 1.4), (2, 78, .8), (3, 76, 1.6), (5, 74, .7), (6, 78, 1.7)],
    [(0, 76, 2.6), (3, 73, .75), (4, 76, .8), (5, 81, 1.5), (7, 85, .75)],
    [(0, 83, 1.4), (2, 81, .8), (3, 78, 1.6), (5, 74, .7), (6, 78, 1.7)],
    [(0, 79, 2.6), (3, 83, .75), (4, 86, 1.6), (6, 83, .7), (7, 79, .7)],
    [(0, 81, 1.4), (2, 78, .8), (3, 81, 1.6), (5, 86, .7), (6, 90, 1.5)],
    [(0, 88, 2.4), (3, 85, .82), (4, 81, 2.6)],
    [(0, 76, 2.6), (4, 73, .73), (5, 76, .72), (6, 81, 1.1), (7.5, 85, .39)],
]


def score():
    b = Dance(144, 312)
    for i, motif in enumerate(TOP):
        bar = 4 * i
        bass, chord = HARMONY[i % 4 if i < 8 else 3]
        for j in range(4):
            beat = bar + j
            if i < 8 or j == 0:
                b.drum("kick", beat, 1.18)
                b.drum("open", beat + .5, .13, .34)
                b.drum("hat", beat + .25, .058, -.31)
                b.drum("hat", beat + .75, .078, -.25)
                b.synth("sub", beat + .465, bass, .39, .72, bend=1.25)
                b.synth("stab", beat + .47, bass + 12, .33, .34, 0, wet=.05)
                if i >= 4:
                    b.drum("ride", beat, .061, -.38)
            if j % 2 and i < 8:
                b.drum("clap", beat - .021, .57, .18)
                b.drum("snare", beat, .44, -.08)
        for j, key in enumerate(chord):
            b.synth("pad", bar, key, 3.75, .166, (-1)**j * .21, wet=.28)
            if i < 8:
                for off in (.5, 1.5, 2.5, 3.5):
                    b.synth("stab", bar + off, key + 12, .3, .098, (j - 1) * .19, wet=.12)
        for start, key, length in motif:
            on = bar + start / 2
            b.synth("lead", on, key, length / 2, .295, .04, bend=-1.7 if length > 1 else 0, wet=.30)
            b.synth("lead", on, key - 12, length / 2, .26, -.09, bend=-.65, wet=.18)
        if i in (0, 4):
            b.drum("crash", bar, .152)
            b.drum("down", bar, .113)
        if i in (3, 8):
            b.drum("rise", bar + 2, .148)
            for j in range(8 if i == 8 else 4):
                b.drum("snare", bar + 3.75 - j * .25, .47 - .042 * j, -.15 + .05 * j)
        if i == 8:
            for j in range(16):
                b.synth("arp", bar + j / 4, chord[j % 3] + (12 if j % 4 else 24),
                        .16, .21, (-1)**j * .56, wet=.35)
    return b


if __name__ == "__main__":
    export(__file__, score())
