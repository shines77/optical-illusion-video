"""Sidewalk Parade — 120 BPM, a two-beat pickup and seven bars."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from groove import Combo
from soundtrack import export

# Root, three upper guitar strings, brass accents (sixteenth, pitch, gate).
BARS = [
    (38, [60, 65, 69], [(0, 74, 1.5), (3, 77, .7), (6, 81, 1.6), (11, 79, .65), (14, 77, .85)]),
    (31, [59, 65, 69], [(2, 76, .75), (4, 74, 1.8), (9, 71, .74), (12, 74, 1.35)]),
    (34, [62, 65, 69], [(0, 77, 1.7), (3, 74, .75), (6, 72, 1.5), (11, 74, 1.0)]),
    (33, [61, 64, 67], [(0, 73, 1.0), (2, 76, .8), (4, 79, 2.2), (10, 76, .68), (12, 73, 1.75)]),
    (38, [60, 65, 69], [(0, 74, 1.5), (3, 77, .7), (6, 81, 1.6), (11, 84, .72), (14, 81, .8)]),
    (31, [59, 65, 69], [(2, 79, .75), (4, 76, 1.8), (9, 74, .74), (12, 71, 1.45)]),
    (33, [61, 64, 67], [(0, 73, 1), (2, 76, .8), (4, 81, 2.7), (10, 79, .7), (12, 76, 1.4)]),
]


def score():
    b = Combo(120, 445, .019)
    for j, note in [(0, 38), (2, 50), (3, 48), (6, 45)]:
        b.string(j, note, 1.45 if not j else .72, .65, "pop", -.05)
    b.drums("kick", 0, .93)
    for j, v in [(2, .52), (3, .43), (4, .63)]:
        b.drums("rim", j, v)
    b.drums("scratch", 5, .23, -.34)
    b.drums("scratch", 6.54, .17, .34)
    for i, (root, keys, melody) in enumerate(BARS):
        s = 8 + i * 16
        if i in (0, 4):
            b.drums("crash", s, .136, -.49)
        for j in (0, 4, 8, 12):
            b.drums("kick", s+j, .99 if j % 8 == 0 else .72)
            if j in (4, 12):
                b.drums("rim", s+j+.038, .51)
                b.drums("clap", s+j-.05, .22, .27)
            b.drums("open" if j in (4, 12) else "hat", s+j+2, .138, .45)
            b.drums("shake", s+j+.95, .072, -.55)
            b.drums("hat", s+j+3, .062, .34)
        if i in (1, 3, 6):
            b.drums("rim", s+13, .18)
            b.drums("tom", s+14, .44, -.23)
            b.drums("tom", s+15, .28, .27)
        bass = [(0, 0, 2.5), (3, 12, .72), (6, 7, 1.4), (8, 0, 1.52),
                (10, 12, .79), (11, 10, .7), (14, 7, .91)]
        for j, interval, length in bass:
            if root == 34 and interval == 10:
                interval = 9
            b.string(s+j, root+interval, length, .61 if not interval else .47, slide=-2 if j==10 else 0)
        for j in (1, 5, 7, 9, 13):
            b.chop(s+j, .082, -.57)
        for j, length in [(2, .59), (6, .79), (10, .52), (13, .58), (15, .48)]:
            b.strum(s+j, keys, length, .164 if j != 13 else .10, -.52)
        for j, note, length in melody:
            b.horn(s+j, note, length, .258, .09, fall=length>1.7)
            if length > 1:
                b.horn(s+j, note-12, length*.9, .20, -.21)
                b.horn(s+j, min(keys, key=lambda n: abs(note-5-n)), length*.85, .102, .41)
        for j, interval in [(7, 12), (9, 15 if root == 38 else 16), (10, 19), (15, 12)]:
            b.string(s+j, root+interval+12, .71, .208, "guitar", .63, slide=-1.6 if j==10 else 0)
    return b


if __name__ == "__main__":
    export(__file__, score())
