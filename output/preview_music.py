"""Audio-only desk for 15-second previews. Uses band levels, never demo samples."""
import hashlib
import wave
from pathlib import Path

import numpy as np

from soundtrack import Band, N, RATE, sine, times, envelope


class Desk(Band):
    def __init__(self, bpm, seed):
        super().__init__(bpm, seed)
        self.step = self.beat / 4
        self.dry = Band(bpm, seed + 1)

    def put(self, pos, y, gain, pan=0, send=.1, ms=0):
        self.mix((pos + ms * .001 / self.step) / 4, y, gain, pan, send)

    def kick(self, pos, gain, deep=False):
        t = times(.31)
        if deep:
            # Fast downward sweep with a pitched tail that clears the offbeat.
            knots = [0, .005, .017, .028, .05, .075, .10, .13, .19, .27]
            pitch = [670, 260, 162, 125, 87, 62, 51, 49, 49, 45]
            amp = [0, .27, .46, .49, .46, .45, .39, .38, .32, 0]
        else:
            knots = [0, .003, .009, .023, .047, .083, .107, .15, .20, .26]
            pitch = [1100, 340, 165, 114, 80, 58, 50, 46, 44, 43]
            amp = [0, .38, .58, .49, .44, .4, .38, .26, .13, 0]
        phase = np.cumsum(np.interp(t, knots, pitch)) / RATE
        y = (sine(phase) + .115 * sine(2 * phase - .1)) * np.interp(t, knots, amp)
        y += self.noise(t, 840, 3400) * np.exp(-t * 220) * (.03 if deep else .137)
        self.dry.mix(pos / 4, y, gain, 0, 0)
        idx = (round(pos * self.step * RATE) + np.arange(t.size)) % N
        self.duck[idx] *= 1 - (.20 if deep else .45) * np.exp(-t * 13.3)

    def snare(self, pos, gain=1, ms=0):
        t = times(.215)
        y = .38 * sine(229*t + .345*(1-np.exp(-155*t))) * np.exp(-t*20)
        y += .162 * sine(517*t + .15) * np.exp(-t*26)
        y += .147 * self.noise(t, 1050, 13600) * np.exp(-t*23)
        self.put(pos, y*envelope(t, .0006, .015), gain, -.04, .21, ms)
        for j in range(3):
            clap = self.noise(t, 1360, 8800) * np.exp(-t * (24 if j == 2 else 102))
            self.put(pos, clap, gain*.084, (j-1)*.73, .37, ms + 9*j-7)

    def hat(self, pos, gain, decay, pan):
        t = times(min(.88, 6/decay))
        y = self.noise(t, 7950, 14000) + .26*self.noise(t, 3100, 8000)
        y += sum(.15*sine(t*h) for h in (5811, 7281, 8646, 10185, 12111))
        self.put(pos, y * np.exp(-t*decay) * envelope(t, .0012, .009),
                 gain, pan, .23, self.rng.uniform(-4, 5))

    def room_mix(self, send):
        t = times(.49)
        for ch in range(2):
            ir = self.noise(t, 490, 7800) * np.exp(-t * 12)
            ir[:590] = 0
            ir /= np.linalg.norm(ir)
            ir[1382 + 563*ch] += .61
            x = .78*self.room[:, ch] + .22*self.room[:, 1-ch]
            self.bus[:, ch] += send*np.fft.irfft(np.fft.rfft(x)*np.fft.rfft(ir, N))
        return self.bus * self.duck[:, None] + self.dry.bus

    def master(self, target, width, level):
        # Smooth, capped adjustments to broad bands. No timing or note information.
        mix = self.room_mix(width)
        t = (np.arange(N)-N//2)/RATE
        w = np.exp(-np.abs(t)*22)
        rms = np.sqrt(np.maximum(1e-6, np.fft.irfft(
            np.fft.rfft((mix**2).mean(1))*np.fft.rfft(np.fft.ifftshift(w/w.sum())))))
        mix /= np.maximum(rms[:, None], .10) ** .50
        mix *= .23 / mix.std()
        edges = np.array([20,50,100,170,250,350,500,700,1000,1500,2000,3000,4500,7000,10000,14000,20000])
        f = np.fft.rfftfreq(N, 1/RATE)
        z = np.fft.rfft(mix, axis=0)
        power = 2*abs(z.mean(1)/N)**2
        db = 10*np.log10(np.histogram(f, edges, weights=power)[0]+1e-12)
        centers = np.sqrt(edges[:-1]*edges[1:])
        curve = np.interp(f, np.r_[0,centers,23000], np.r_[-50,np.clip(target-db,-8,7)*.82,-20])
        out = np.fft.irfft(z * (10**(curve/20))[:, None], axis=0)
        out = np.tanh(out * level / out.std())
        return out * (.805 / abs(out).max())


def preview(script, x, filename="bgm-01.wav"):
    source = Path(script).resolve().parent
    root = source.parents[1]
    dest = root / "assets" / source.name / filename
    dest.parent.mkdir(parents=True, exist_ok=True)
    assert x.shape == (N, 2) and np.isfinite(x).all() and abs(x).max() < 1
    with dest.open("xb") as file, wave.open(file, "wb") as wav:
        wav.setparams((2, 2, RATE, N, "NONE", ""))
        wav.writeframes(np.rint(x*32767).astype("<i2").tobytes())
    print(dest, hashlib.sha256(dest.read_bytes()).hexdigest())
