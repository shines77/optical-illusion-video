"""Snapback — a four-bar call with a drum break and a four-bar full-band response."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from groove import Combo
from soundtrack import export

# A muted low string and a popped high string trade short syncopated figures.
# Start position, pitch, gate (sixteenths). F minor pentatonic with a blue note.
A = [(0,41,1.05), (1,41,.53), (3,53,.87), (5,48,.69), (6,51,.74),
     (8,41,1.13), (9,41,.64), (11,56,1.13), (13,53,.77), (14,51,1.12)]
B = [(0,41,1.05), (1,41,.53), (3,53,.87), (5,48,.69), (6,51,.74),
     (8,39,1.17), (10,48,.92), (11,49,.67), (12,51,1.18), (14,48,.61)]
C = [(0,37,1.09), (1,37,.62), (3,53,.83), (5,49,.8), (6,48,.76),
     (8,39,1.11), (9,39,.6), (11,51,.9), (13,48,.65), (14,46,.91)]
D = [(0,41,1.17), (2,44,.64), (3,46,1.11), (6,48,1.28),
     (9,60,.7), (10,58,.73), (11,56,.7), (12,53,1.09), (14,51,.68), (15,48,.72)]
E = [(0,41,1.09), (1,41,.54), (3,53,.83), (5,48,.6), (6,51,.85),
     (8,41,1.14), (10,53,.81), (11,56,.65), (12,58,1.04), (14,60,1.3)]
F = [(0,41,1.2), (1,41,.54), (3,53,.95), (6,51,.71), (7,48,.68),
     (8,36,1.1), (10,48,.72), (11,51,.74), (12,52,1.14), (15,39,.62)]


def score():
    b = Combo(128, 241, .012, level=.755)
    for i, notes in enumerate((A, B, A, D, A, E, C, F)):
        s = 16 * i
        for j, note, gate in notes:
            amp = .53 if note < 46 else .41
            slide = -2.5 if j in (11, 14) and note >= 51 else 0
            b.string(s+j, note, gate, amp, "pop", -.06, slide)
            if note >= 46:
                b.string(s+j, note+12, .49, .086 if i<4 else .15, "guitar", .32, offset=.009)
        for j in (2, 4, 7, 10, 12, 15):
            b.chop(s+j, .043 if i < 4 else .081, -.24)
        if i == 3:
            b.drums("kick", s, .82)
            continue
        for j in (0, 4, 8, 12):
            b.drums("kick", s+j, .97 if i < 4 else 1.09)
            if i < 4:
                continue
            if j in (4, 12):
                b.drums("clap", s+j-.06, .36, -.13)
                b.drums("rim", s+j+.018, .37, .05)
            b.drums("hat", s+j+1, .058, -.4)
            b.drums("open", s+j+2, .115, .42)
            b.drums("shake", s+j+3, .064, -.39)
        if i >= 4:
            for j in (0, 6, 8, 14):
                root = 29
                if i == 6:
                    root = 37 if j < 8 else 39
                elif i == 7 and j >= 8:
                    root = 36
                b.string(s+j, root, 2.2 if j % 8 == 0 else 1.36, .295)
            for j in (2, 5, 10, 13):
                chord = [60, 63, 68]
                if i == 6:
                    chord = [60, 65, 68] if j < 8 else [58, 63, 67]
                elif i == 7 and j >= 8:
                    chord = [58, 64, 67]
                b.strum(s+j, chord, .57, .12, -.47)
        if i == 4:
            b.drums("crash", s, .10, .46)
        if i == 7:
            b.drums("rim", s+13, .19)
            b.drums("tom", s+14, .37, -.38)
    return b


if __name__ == "__main__":
    export(__file__, score())
