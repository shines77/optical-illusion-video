"""Corner Dash. A three-beat pickup, six bars and a three-beat turnaround."""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from preview_music import Desk, preview
from soundtrack import RATE, envelope, sine, times


TONE = [-29,-17,-18,-22,-25,-27,-28,-29,-29,-31,-29,-31,-33,-34,-33,-41]


def bass(b, pos, key, gate, gain=1, slide=0):
    t = times(gate*b.step + .024)
    f = 440*2**((key-69)/12)
    x = f*(t + .0016*(1-np.exp(-115*t)) + .021*(2**(slide/12)-1)*(1-np.exp(-t/.021)))
    y = sine(x) + .55*sine(2*x+.07) + .165*sine(3*x) - .16*sine(4*x)
    for k in range(5, 32):
        y += .28*np.cos(k*.93)*sine(k*x*(1+.000008*k*k))*np.exp(-t*k)/k**.75
    y = .51*np.tanh(y*.94)*np.exp(-2.36*t)
    y += .043*b.noise(t,1150,4900)*np.exp(-t*150)
    b.put(pos,y*envelope(t,.0018,.035),gain,0,.022,3)


def guitar(b, pos, chord, amp, gate=.64, pan=-.64):
    # Separate string attacks, including the pick scrape on stopped chords.
    for i,n in enumerate(chord):
        t = times(gate*b.step+.046)
        f = 440*2**((n-69+b.rng.uniform(-.09,.09))/12)
        x = f*(t+.00051*(1-np.exp(-t*100)))
        y = np.zeros_like(t)
        for k in range(1,min(36,int(14400/f))):
            color = np.sin(k*.48)*np.cos(.33*k)*(1+2.3*np.exp(-((f*k-2400)/820)**2))
            y += color*sine(k*x*np.sqrt(1+.000023*k*k))*np.exp(-t*(6+.0019*f*k))/k**.83
        y += b.noise(t,1600,7900)*.21*np.exp(-87*t)
        b.put(pos,np.tanh(1.5*y)*envelope(t,.0009,.039),amp,pan,.34,4*i-4)
    t = times(.062)
    b.put(pos,b.noise(t,1140,6400)*np.exp(-42*t),amp*.77,pan,.23,-8)


def horns(b,pos,notes,gate,gain=1,fall=0):
    # High trumpets, a lower reed and a trombone. Spread their breaths and bends.
    for j,(key,pan,color) in enumerate(zip(notes,[-.76,.65,.15,-.23],[2600,2210,1570,1170])):
        t = times(gate*b.step+.073)
        f = 440*2**((key+b.rng.uniform(-.12,.12)-69)/12)
        breath = .012 + .005*j
        x = f*(t-.0027*(1-np.exp(-t*72)) + .000155*sine(5.3*t+j*.12))
        x -= f*fall*2.9*np.maximum(t-t[-1]+.109,0)**2
        y = np.zeros_like(t)
        env = (1-np.exp(-t/breath))*np.clip((t[-1]-t)/.077,0,1)
        for k in range(1,min(38,int(16000/f))):
            bell = .42 + 1.85*np.exp(-((f*k-color)/(color*.54))**2)
            weight = bell/k**.85 * (1.23 if k==1 else 1)
            y += weight*sine(k*x-.035*k**1.32)*env**(1+.15*k)*np.exp(-t*.38*k)
        y += .073*b.noise(t,1000,7200)*env
        b.put(pos,np.tanh(y*1.33),.078*gain,pan,.54,5*j-6)


def scratch(b,pos):
    t = times(.097)
    v = np.cumsum(.18+1.42*sine(t*7.4))/RATE
    y = sum(sine(v*f) for f in (510,970,1530,2270,2940))/4
    y += b.noise(t, 2100, 4500)*.26
    b.put(pos,y*np.sin(np.pi*t/t[-1]),.091,.21,.16)


def score():
    b = Desk(120,586)
    # Tight snare pickup. Its last three beats also resolve the turnaround.
    bass(b,0,38,1.66)
    for p in (2.42,3.35,4.32):
        b.snare(p,.94)
    for p,k in [(1.05,62),(2.48,64),(5.4,64),(6.6,62),(9.34,67),(10.58,69)]:
        guitar(b,p,[k-12,k],.082,.52,.39)
    for p in (6.9,8.13,9.35):
        scratch(b,p)
    bass(b,7,41,1.32,.89,-2)
    bass(b,9,43,.92)
    bass(b,10.45,45,.97)
    # D minor seventh, G ninth and dominant turnaround.
    dm = [60,65,69,74]
    g9 = [59,62,65,69]
    a7 = [61,64,67,69]
    riff = [(0,[81,77,72,62],1.14),(2,[81,77,72,62],.67),
            (3.93,[84,81,77,65],.82),(7,[79,76,72,60],1.79),
            (10.07,[77,74,69,57],1.24),(13,[81,77,72,62],.67),
            (14.8,[79,76,72,60],.68)]
    answer = [(0,[79,77,71,62],.92),(2,[79,77,71,62],.81),
              (4,[81,77,74,59],1.66),(9.92,[76,74,71,55],.68),
              (11.91,[77,74,71,59],.92),(13.95,[79,77,71,62],1.57)]
    for bar in range(7):
        s = 12 + bar*16
        short = bar==6
        odd = bar%2
        chord = a7 if short else g9 if odd else dm
        root = 33 if short else 31 if odd else 38
        for j in range(0,12 if short else 16,4):
            b.kick(s+j,1.22)
            if j in (4,12):
                b.snare(s+j,1.34,4)
            b.hat(s+j,.031,56,-.28)
            b.hat(s+j+1,.021,39,.62)
            b.hat(s+j+2,.089,13,.29)
            b.hat(s+j+3,.027,49,-.49)
        if bar in (0,4):
            b.hat(s,.117,4.45,-.63)
            b.hat(s+.04,.085,4.64,.62)
        low = [(0,0,1.71),(3,12,.89),(4,0,1.49),(6,7,.84),(7,10,.78),(8,12,1.68),
               (10,7,.98),(12,0,1.6),(14,7,.81),(15,10,.7)]
        for j,k,d in low:
            if short and j>=12:
                continue
            bass(b,s+j,root+k,d,1 if k==0 else .84,-2 if j==8 else 0)
        for j in (1,3,6.1,8,9.12,13,14.1):
            if short and j>=11:
                continue
            guitar(b,s+j,chord if j in (3,6.1,9.12,14.1) else chord[1:],
                   .098 if j in (3,6.1,9.12,14.1) else .049,.41 if j in (1,5,8,13) else .62)
        for j in (5.1,6.35,10.85):
            if not odd or j<8:
                guitar(b,s+j,[chord[int(j)%3]-12,chord[int(j)%3]],.079,.71,.74)
        if short:
            horns(b,s,[81,76,73,57],1.18)
            horns(b,s+2,[81,76,73,57],.8)
            horns(b,s+4,[79,76,73,57],1.98,1,.29)
            for j in (8.12,9.2,10.4):
                b.snare(s+j,.76)
        else:
            for j,notes,d in (answer if odd else riff):
                if (bar in (2,5) and j>9) or (odd and j<4) or (not odd and j==13):
                    continue
                horns(b,s+j,notes,.71*d,1.04 if j<5 else .84,.13 if d>1.5 else 0)
            if bar in (2,5):
                for j in (10.1,11.45,13.2):
                    scratch(b,s+j)
                guitar(b,s+14,[62,67],.105,1,.38)
        # A high, lightly bowed reply floats over the dry rhythm section.
        for j, n, size in [(0,81,4.7), (7,84,3.3), (10,81,1.4), (14,79,1.6)]:
            if short and j>5:
                continue
            n += (-2 if odd else 0)
            for side in (-1,1):
                t = times(size*b.step+.077)
                x = 440*2**((n-69 + side*.119)/12)*(t+.00016*sine(t*5.2))
                y = sum(sine(x*k+side*k*.32)/k**.93 for k in range(1,13))
                b.put(s+j, y*envelope(t,.049,.099), .046, side, .52, 21+side*11)
    return b.master(TONE, 1.32, .299)


if __name__ == "__main__":
    preview(__file__, score(), "bgm-03.wav")
