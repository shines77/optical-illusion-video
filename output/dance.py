"""Dance-pop synthesis for 15-second loops. Time positions are in quarter notes."""

import numpy as np

from soundtrack import Band, RATE, N, times, envelope, sine


def filter_audio(x, low, high):
    f = np.fft.rfftfreq(len(x), 1 / RATE)
    response = (1 - np.exp(-(f / low) ** 4)) / (1 + (f / high) ** 6)
    return np.fft.irfft(np.fft.rfft(x, axis=0) * response[:, None], n=len(x), axis=0)


class Dance(Band):
    def __init__(self, bpm, seed, ceiling=.79):
        super().__init__(bpm, seed)
        self.ceiling = ceiling
        self.rhythm = Band(bpm, seed + 1)

    def drum(self, name, beat, gain=1, pan=0):
        length = dict(kick=.38, clap=.29, hat=.083, open=.22, ride=.43, snare=.2,
                      crash=1.35, rise=self.beat * 2, down=self.beat * 1.6)
        t = times(length[name])
        if name == "kick":
            f = 53 if self.beat > .44 else 49
            phase = f * t + 2.35 * (1 - np.exp(-62 * t)) + .55 * (1 - np.exp(-14 * t))
            y = np.tanh(1.8 * (sine(phase) + .28 * sine(phase * 2)) * np.exp(-t * 8.8))
            y += .26 * self.noise(t, 2100, 6200) * np.exp(-210 * t)
            # The kick itself stays outside the sidechain.
            j = (round(beat * RATE * self.beat) + np.arange(len(t))) % N
            self.duck[j] *= 1 - .85 * np.minimum(t / .003, 1) * np.exp(-(t / .118) ** 1.6)
        elif name in ("clap", "snare"):
            y = np.zeros_like(t)
            for d, decay in [(0, 175), (.009, 200), (.018, 155), (.026, 24)]:
                y += self.noise(t, 1100, 8300) * (t >= d) * np.exp(-np.maximum(t - d, 0) * decay)
            y = .33 * y + .21 * self.noise(t, 680, 2000) * np.exp(-t * 17)
            y += (.32 if name == "clap" else .69) * sine(196 * t + .8 * (1 - np.exp(-90 * t))) * np.exp(-26 * t)
        elif name in ("rise", "down"):
            # White-noise sweep and tonal lift into a phrase boundary.
            u = t / t[-1] if name == "rise" else 1 - t / t[-1]
            y = u ** 2 * self.noise(t, 2700, 12000)
            if name == "rise":
                y += .5 * u ** 3 * sine(360 * t + 450 * t * u)
        else:
            decay = dict(hat=70, open=15, ride=8, crash=4.5)[name]
            y = self.noise(t, 7500 if name != "crash" else 4600, 13700)
            y += sum(.18 * sine(t * f) for f in (6799, 8610, 8839, 10341, 11613))
            y *= np.exp(-decay * t)
        self.rhythm.mix(beat, y * envelope(t, .00055, .012), gain, pan, 0 if name == "kick" else .22)

    def synth(self, voice, at, key, beats, volume, pan=0, bend=0, wet=.22):
        tail = dict(sub=.022, stab=.073, pad=.13, chop=.048, lead=.064, arp=.055)[voice]
        t = times(self.beat * beats + tail)
        f = 440 * 2 ** ((key - 69) / 12)
        slide = (2 ** (bend / 12) - 1) * .021 * (1 - np.exp(-t / .021))
        x = f * (t + slide)
        if voice == "sub":
            x += .048 * (1 - np.exp(-79 * t))
            bite = np.exp(-14 * t)
            a = sine(x) + .40 * sine(x * 2) + .20 * sine(x * 3)
            for k in range(4, 16):
                a += (.10 + .82 * bite) * sine(k * x) / k
            self.mix(at, np.tanh(1.24 * a) * envelope(t, .003, tail) * np.exp(-t * .84),
                     volume, 0, 0)
            return
        if voice == "chop":
            # A shifting pair of vowel resonances over a pitched pulse train.
            x += .065 * sine(5.1 * t) * np.minimum(t / .18, 1)
            u = np.exp(-t * 12)
            a = np.zeros_like(t)
            for k in range(1, min(23, int(11000 / f))):
                hz = k * f
                amp = (.49 / k + .62 * np.exp(-((hz - 650 + 230 * u) / 255) ** 2)
                       + .32 * np.exp(-((hz - 1320 - 640 * u) / 360) ** 2)
                       + .13 * np.exp(-((hz - 2870) / 490) ** 2))
                a += amp * sine(x * k)
            a += .035 * self.noise(t, 3400, 9800)
            self.mix(at, a * np.exp(-1.45 * t) * envelope(t, .009, tail), volume, pan, wet)
            return
        # Detuned, stereo stacks. High partials shut earlier on short notes.
        widths = {"lead": 12, "pad": 16, "arp": 5, "stab": 8}
        detune = widths[voice]
        shape = {"lead": 1.17, "pad": 1.25, "arp": 1.12, "stab": .99}[voice]
        decay = {"lead": .48, "pad": .46, "arp": 8, "stab": 5.4}[voice]
        voices = (-1, -.44, 0, .44, 1) if voice in ("lead", "pad") else (-1, 0, 1)
        for offset in voices:
            p = x * 2 ** (offset * detune / 1200) + .13 * offset
            a = np.zeros_like(t)
            for k in range(1, min(20, int(13900 / f))):
                a += sine(k * p) * np.exp(-decay * t * (1 + k * .27)) / k ** shape
            if voice == "lead":
                a += .29 * sine(p * 2) + .14 * sine(p * 3)
            a *= envelope(t, .025 if voice == "pad" else .003, tail)
            self.mix(at, a, volume / len(voices) ** .68, np.clip(pan + offset * .72, -.94, .94), wet)

    def master(self):
        # All taps and reverb are circular. Delay tails survive the return to bar one.
        send = self.room + self.rhythm.room
        echo = np.zeros_like(send)
        for beats, gain in [(.75, .57), (1.5, .28), (2.25, .13)]:
            echo += np.roll(send[:, ::-1], round(RATE * self.beat * beats), axis=0) * gain
        t = times(1.35)
        for ch in range(2):
            ir = self.noise(t, 370, 7200) * np.exp(-t * 5)
            ir[:1100] = 0
            ir /= np.linalg.norm(ir)
            echo[:, ch] += np.fft.irfft(np.fft.rfft(send[:, ch]) * np.fft.rfft(ir, N))
        instruments = self.bus + filter_audio(echo, 320, 6000)
        mix = instruments * self.duck[:, None] + self.rhythm.bus
        mix = filter_audio(mix, 27, 17600)
        # Linked short-term gain, with a soft ceiling to retain kick transients.
        energy = (mix * mix).mean(axis=1)
        kernel = np.exp(-np.abs(np.arange(N) - N // 2) / (.09 * RATE))
        rms = np.sqrt(np.fft.irfft(np.fft.rfft(energy) * np.fft.rfft(np.fft.ifftshift(kernel / kernel.sum()))))
        mix /= np.maximum(rms[:, None], .15) ** .36
        mix = np.tanh(mix * (.246 / mix.std()))
        return self.ceiling * mix / np.max(np.abs(mix))
