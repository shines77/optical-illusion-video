"""Original funk arrangements. Sixteenth-note timing and a circular stereo mix."""

import numpy as np

from soundtrack import Band, RATE, N, envelope, sine, times


class Combo(Band):
    def __init__(self, bpm, seed, swing, level=.73):
        super().__init__(bpm, seed)
        self.swing = swing
        self.level = level
        self.kicks = Band(bpm, seed + 1)

    def time(self, step):
        return step / 4 + (self.swing if step % 2 == 1 else 0)

    def drums(self, voice, step, gain, pan=0):
        # Independent noise excitations for each drum, even on repeated figures.
        t = times({"kick": .33, "rim": .24, "clap": .24, "hat": .09, "open": .29,
                   "shake": .114, "tom": .32, "crash": 1.04, "scratch": .142}[voice])
        if voice == "kick":
            phase = 48 * t + 5.1 * (1 - np.exp(-t * 33)) + 1.3 * (1 - np.exp(-t * 116))
            y = np.tanh(1.54 * sine(phase) * np.exp(-8 * t))
            y += .36 * sine(phase * 1.94) * np.exp(-t * 30)
            y += .23 * self.noise(t, 1600, 5300) * np.exp(-t * 200)
            j = (round(self.time(step) * self.beat * RATE) + np.arange(len(t))) % N
            self.duck[j] *= 1 - .34 * np.minimum(t / .003, 1) * np.exp(-(t / .095) ** 2)
            self.kicks.mix(self.time(step), y * envelope(t, .00065, .04), gain, 0, 0)
            return
        if voice in ("rim", "tom"):
            pitch = 202 if voice == "rim" else 108
            phase = pitch * t + .9 * (1 - np.exp(-t * 75))
            y = (sine(phase) + .43 * sine(phase * 1.69) + .28 * sine(phase * 2.32)) * np.exp(-t * 23)
            y += .42 * self.noise(t, 630, 2300) * np.exp(-t * 56)
            if voice == "rim":
                y += .52 * self.noise(t, 2300, 11900) * np.exp(-t * 24)
                y += .22 * sine(905 * t) * np.exp(-34 * t)
        elif voice == "clap":
            y = sum(self.noise(t, 900, 6350) * (t >= d) * np.exp(-np.maximum(0, t-d) * r)
                    for d, r in [(0, 140), (.007, 155), (.014, 160), (.023, 25)])
        elif voice == "scratch":
            v = np.cumsum(.30 + 1.5 * sine(6 * t)) / RATE
            y = sum(sine(v * f) for f in (900, 1435, 1865, 2745, 3110)) / 3
            y *= np.sin(t / t[-1] * np.pi)
        else:
            y = self.noise(t, 7700 if voice != "crash" else 4700, 13800)
            y += sum(.12 * sine(t * f) for f in (6378, 8122, 9651, 10372))
            y *= np.exp(-t * {"shake": 29, "hat": 58, "open": 14, "crash": 4.55}[voice])
            if voice == "shake":
                y *= np.minimum(t / .024, 1)
        self.mix(self.time(step), y * envelope(t, .00065, .014), gain, pan, .22)

    def string(self, step, key, gate, gain, voice="bass", pan=0, slide=0, offset=0):
        # Pick position and bridge pickup give each harmonic a different weight.
        duration = self.beat * gate / 4
        release = .022 if voice != "guitar" else .043
        t = times(duration + release)
        f = 440 * 2 ** ((key - 69) / 12)
        x = f * (t + .018 * (2 ** (slide / 12) - 1) * (1 - np.exp(-t / .018)))
        x += .054 * (1 - np.exp(-73 * t))
        bite = self.rng.uniform(.86, 1.10)
        if voice == "bass":
            a = sine(x) + .47 * sine(2 * x) + .17 * sine(3 * x) + .11 * sine(4 * x)
            for k in range(5, 19):
                a += .105 * np.sin(.45 * k) * sine(x * k) * np.exp(-t * k * 1.75)
            a += .13 * self.noise(t, 1300, 4300) * np.exp(-t * 125)
            a = np.tanh(1.32 * a * np.exp(-t * 2.3))
        else:
            guitar = voice == "guitar"
            a = np.zeros_like(t)
            pick = self.rng.uniform(.105, .151)
            for k in range(1, min(47, int(13200 / f))):
                hz = k * f
                resonance = .92 * np.exp(-((hz - 1850) / 800) ** 2)
                if guitar:
                    weight = (1.15 + resonance) * np.sin(k * pick * np.pi) / k ** .81
                else:
                    # Octave pops have a hollow low midrange and a nasal upper register.
                    weight = (1 if k == 1 else .36 if k == 2 else .14 / k)
                    weight += (.19 + .16 * np.cos(k * np.pi)) * resonance * .58
                    weight *= (-1 if k % 2 == 0 else 1)
                decay = (4.2 if guitar else 3) + .00165 * hz
                phase = k * x * np.sqrt(1 + .000022 * k * k)
                a += weight * sine(phase) * np.exp(-decay * t)
            a += .11 * self.noise(t, 1500, 5900) * np.exp(-t * 115)
            a += .024 * self.noise(t, 960, 3600) * np.exp(-abs(t - duration) * 120)
            a = np.tanh(1.47 * a)
        self.mix(self.time(step) + offset, a * envelope(t, .0017, release), gain * bite, pan,
                 {"bass": .024, "guitar": .20, "pop": .097}[voice])

    def strum(self, step, keys, gate, gain, pan):
        for i, key in enumerate(keys):
            self.string(step, key, gate, gain, "guitar", pan, offset=.009 * i)

    def chop(self, step, gain, pan):
        # Short unpitched muted strum.
        t = times(.078)
        y = self.noise(t, 1200, 4600) * np.exp(-64 * t)
        y += .8 * sine(271 * t + .78 * (1 - np.exp(-60 * t))) * np.exp(-t * 89)
        self.mix(self.time(step), y * envelope(t, .001, .01), gain, pan, .11)

    def horn(self, step, key, gate, gain, pan=0, fall=False):
        # A pair of slightly separated attacks with a breath transient and lip bend.
        for side in (-1, 1):
            t = times(gate * self.beat / 4 + .068)
            f = 440 * 2 ** ((key + side * .055 - 69) / 12)
            x = f * (t - .0029 * (1 - np.exp(-t * 68)) + .00010 * sine(t * 5.42))
            if fall:
                x -= f * 1.85 * np.maximum(0, t - t[-1] + .12) ** 2
            y = np.zeros_like(t)
            for k in range(1, min(16, int(12000 / f))):
                strength = (.78 + 1.18 * np.exp(-((k*f - 1160) / 870) ** 2)) / k ** .96
                y += strength * sine(k * x) * np.exp(-k * t * 1.18)
            y += .048 * self.noise(t, 1400, 5350) * np.exp(-t * 30)
            y *= envelope(t, .014 + side * .003, .068)
            self.mix(self.time(step) + side * .007, y, gain * .6, pan + side * .27, .26)

    def master(self):
        # Short stereo room. Circular sends retain the final note's tail at frame zero.
        t = times(.65)
        for c in range(2):
            ir = self.noise(t, 380, 5800) * np.exp(-t * 10)
            ir[:720] = 0
            ir /= np.linalg.norm(ir)
            ir[int((.027 + .012*c) * RATE)] += .60
            signal = self.room[:, c] * .7 + self.room[:, 1-c] * .3
            self.bus[:, c] += np.fft.irfft(np.fft.rfft(signal) * np.fft.rfft(ir, N))
        mix = self.bus * self.duck[:, None] + self.kicks.bus
        mix -= mix.mean(axis=0)
        t = (np.arange(N) - N//2) / RATE
        window = np.exp(-np.abs(t) * 14)
        filt = np.fft.rfft(np.fft.ifftshift(window / window.sum()))
        rms = np.sqrt(np.fft.irfft(np.fft.rfft((mix**2).mean(axis=1)) * filt))
        mix /= np.maximum(rms[:, None], .18) ** .41
        mix = np.tanh(mix * (.263 / mix.std()))
        return self.level * mix / np.max(np.abs(mix))
