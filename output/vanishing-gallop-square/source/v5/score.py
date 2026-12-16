"""Pocket Rider. Eight bars of muted and popped bass with a late disco kit."""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from preview_music import Desk, preview
from soundtrack import RATE, envelope, sine, times


# Timbral landmarks of a muted string and a popped octave, in relative units.
LOW = [159, 58, 36, 4, 5, 4, 3, 14, 9, 2, 1, 4, 1, 1, 1, 1, 1, 4, 5, 6, 9, 6, 4, 6]
POP = [149, 31, 6, 11, 6, 32, 18, 9, 16, 24, 9, 8, 15, 20, 6, 3, 3, 5, 4, 6, 4, 2]
TONE = [-25,-16,-21,-24,-29,-36,-41,-38,-36,-36,-33,-39,-45,-47,-49,-58]


def pluck(b, pos, pitch, gate, gain, slide=0):
    t = times(gate*b.step + .026)
    pop = pitch >= 49
    f = 440 * 2**((pitch-69)/12)
    stretch = .000021 if pop else .000009
    x = f*(t + .0008*(1-np.exp(-120*t)))
    x += f*(2**(slide/12)-1)*.029*(1-np.exp(-t/.029))
    click = b.noise(t, 1450, 3500)*np.exp(-t*124)
    tone = np.zeros_like(t)
    chorus = np.zeros_like(t)
    for k, weight in enumerate(POP if pop else LOW, 1):
        phase = x*k*np.sqrt(1+stretch*k*k) + .08*np.cos(.56*k)
        env = .00116*weight*np.exp(-(2.1+.001*f*k)*t)
        env *= 1 + .08*b.rng.normal()
        tone += env*sine(phase)
        if k > 1:
            chorus += env*sine(phase*1.0028 + .14*k)
    y = tone + click * (.034 if pop else .022)
    y += .03*sine(t*1820 + .33*sine(t*365))*np.exp(-t*90)
    damp = envelope(t, .002, .029)
    b.put(pos,y*damp,gain,0,.16,1)
    # Stereo pickup reflection, leaving the bass fundamental centered.
    for side in [-1,1]:
        b.put(pos,chorus*damp,gain*(.87 if pop else .38),side,.07,9+side*3)


def pick(b, pos, amp, down, pan):
    # Moving resonance for the short wah guitar in the second half.
    t = times(.125)
    f = (1220-640*t/.125) if down else (600+1340*t/.125)
    y = np.zeros_like(t)
    for n in (60,65,68):
        hz = 440*2**((n-69)/12)
        for k in range(1,10):
            y += np.exp(-((k*hz-f)/310)**2)*sine(t*hz*k + n*.076)/k**.66
    b.put(pos, y*np.exp(-t*14)*envelope(t,.009,.026),amp,pan,.27,5)


def score():
    b = Desk(128, 205)
    # Each riff ends differently. Leave the downbeat to the kick.
    base = [(0,41,.82,.94),(2,41,1.04,1),(4,53,1.36,1),(6,41,.59,.73),
            (8,51,1.07,.97),(10,41,.53,.62)]
    turns = [
        [(11,53,.64,.89),(12,48,.7,.7),(14,51,.75,.8),(15,53,.69,.95)],
        [(11,53,1,1),(13,48,.82,.82),(14,44,1.57,1.02)],
        [(11,53,.73,.96),(12,51,.66,.78),(14,48,.7,.83),(15,51,.79,.92)],
        [(11,51,.62,.83),(12,48,1.04,1),(14,44,1.6,.96)]]
    for bar, turn in enumerate((0,1,0,3,2,1,0,3)):
        s = 16*bar
        for j, pitch, gate, amp in base + turns[turn]:
            slide = -2.3 if j == 14 and turn in (1,3) else (-.89 if j in (4, 11) else 0)
            if j in (0, 6, 10):
                gate *= .78
            pluck(b, s+j+.28+b.rng.uniform(-.038,.038), pitch, gate, amp, slide)
        for j in range(0,16,4):
            if bar == 3 and j >= 8:
                continue
            b.kick(s+j,1.02,True)
            if bar >= 4:
                if j in (4,12):
                    b.snare(s+j,.455,3)
                b.hat(s+j+2,.019,17,.47)
                b.hat(s+j+3,.009,46,-.38)
        if bar >= 4:
            for j in (1, 5, 7, 13):
                pick(b, s+j, .041 if j in (1,7) else .032, j!=1, .52 if j==1 else -.56)
            if bar in (4,6):
                b.hat(s,.027,7,-.26)
    return b.master(TONE, .89, .242)


if __name__ == "__main__":
    preview(__file__, score(), "bgm-02.wav")
