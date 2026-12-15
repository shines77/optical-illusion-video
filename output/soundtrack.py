"""Stereo synthesizer and seamless 15-second soundtrack export for square videos."""

import json
import subprocess
import wave
from pathlib import Path

import numpy as np


RATE = 48000
N = 15 * RATE
TAU = 2 * np.pi


def times(duration):
    return np.arange(round(RATE * duration)) / RATE


def envelope(t, attack=0.003, release=0.04):
    return np.minimum(t / attack, 1) * np.minimum((t[-1] - t) / release, 1)


def sine(cycles):
    return np.sin(TAU * cycles)


class Band:
    def __init__(self, bpm, seed):
        self.beat = 60 / bpm
        self.rng = np.random.default_rng(seed)
        self.bus = np.zeros((N, 2))
        self.room = np.zeros((N, 2))
        self.duck = np.ones(N)

    def mix(self, beat, signal, gain, pan=0, wet=0.15):
        # Wrap release tails forward into the first bar, including stereo effect sends.
        start = round(beat * self.beat * RATE) % N
        v = signal[:, None] * gain * np.sqrt([1 - pan, 1 + pan])
        cut = min(len(v), N - start)
        for dest, amount in ((self.bus, 1), (self.room, wet)):
            dest[start:start + cut] += amount * v[:cut]
            if cut < len(v):
                dest[:len(v) - cut] += amount * v[cut:]

    def noise(self, t, low, high):
        f = np.fft.rfftfreq(len(t), 1 / RATE)
        spectrum = np.fft.rfft(self.rng.normal(size=len(t)))
        band = np.minimum(1, f / low) ** 3 / (1 + (f / high) ** 6)
        a = np.fft.irfft(spectrum * band, n=len(t))
        return a / (a.std() + 1e-9)

    def play(self, instrument, beat, key, length, gain, pan=0, wet=0.18):
        duration = length * self.beat
        release = {"piano": .15, "strings": .18, "bell": .21, "marimba": .09}.get(instrument, .045)
        t = times(duration + release)
        f = 440 * 2 ** ((key - 69) / 12)
        x = t * f
        if instrument in ("pluck", "piano"):
            # Stretched partials and beating strings, with faster treble damping.
            piano = instrument == "piano"
            amps = ([1, .55, .31, .22, .12, .07, .115, .05, .028, .04] if piano
                    else [1, .48, .16, .33, .12, .055, .08, .04])
            a = np.zeros_like(t)
            for k, amp in enumerate(amps, 1):
                p = x * k * np.sqrt(1 + (0.00010 if piano else .000034) * k * k)
                tone = .68 * sine(p) + .32 * sine(p * (1.0017 if piano else .997))
                a += amp * tone * np.exp(-t * ((1.15 + .52 * k) if piano else (4 + 1.45 * k)))
            a += .15 * self.noise(t, 850, 5500) * np.exp(-t * 110)
        elif instrument == "marimba":
            a = (sine(x) * np.exp(-5.3 * t) + .38 * sine(3.985 * x) * np.exp(-22 * t)
                 + .10 * sine(9.16 * x) * np.exp(-60 * t))
            a += .18 * self.noise(t, 550, 2800) * np.exp(-145 * t)
        elif instrument == "bell":
            a = sum(amp * sine(x * k) * np.exp(-d * t)
                    for k, amp, d in [(1, 1, 3.4), (2.01, .27, 5), (2.77, .21, 10), (5.4, .12, 24)])
        elif instrument == "whistle":
            bend = -.0028 * (1 - np.exp(-t * 35)) + .00014 * sine(t * 5.6) * np.minimum(1, t * 6)
            phase = x + f * bend
            a = (.90 * sine(phase) + .11 * sine(2 * phase) + .036 * self.noise(t, 1800, 4500))
            a *= np.minimum(t / .032, 1) * (1 - .08 * sine(t * 5.6))
        elif instrument == "bass":
            phase = x + .042 * (1 - np.exp(-85 * t))
            a = (sine(phase) + .40 * sine(2 * phase) + .20 * sine(3 * phase)
                 + .22 * sine(5 * phase) * np.exp(-t * 19)) * np.exp(-1.65 * t)
        elif instrument == "strings":
            a = sum((sine(x * k * .996) + sine(x * k * 1.004) + sine(x * k)) / (k ** 1.25)
                    for k in range(1, 9)) / 3
            a *= np.minimum(1, t / .095)
        else:
            raise ValueError(instrument)
        a *= envelope(t, .0025, release) * self.rng.uniform(.958, 1.042)
        self.mix(beat, a, gain, pan, wet)

    def hit(self, kind, beat, gain, pan=0):
        t = times({"hat": .095, "wood": .12, "snap": .22, "kick": .42, "snare": .32,
                   "open": .32, "crash": 1.15, "tom": .32, "shaker": .14}[kind])
        if kind == "kick":
            phase = 52 * t + 2.9 * (1 - np.exp(-54 * t))
            a = (sine(phase) + .18 * sine(phase * 2)) * np.exp(-12 * t)
            a += .16 * self.noise(t, 1500, 6300) * np.exp(-160 * t)
            j = (round(beat * RATE * self.beat) + np.arange(len(t))) % N
            self.duck[j] *= 1 - .18 * np.exp(-t * 13)
        elif kind in ("hat", "open", "shaker", "crash"):
            decay = {"hat": 54, "open": 13, "shaker": 30, "crash": 4.7}[kind]
            a = self.noise(t, 7700 if kind != "crash" else 4700, 13800) * np.exp(-decay * t)
            if kind == "shaker":
                a *= np.minimum(1, t / .021)
        elif kind in ("snap", "snare"):
            a = self.noise(t, 1150, 7900 if kind == "snare" else 4300)
            a *= sum(np.exp(-np.maximum(0, t - d) * rate) * (t >= d)
                     for d, rate in [(0, 130), (.009, 115), (.018, 24)]) * .58
            pitch = 191 if kind == "snare" else 620
            a += sine(pitch * t + .7 * (1 - np.exp(-100 * t))) * np.exp(-t * 27)
        elif kind == "wood":
            f = self.rng.uniform(470, 670)
            a = (sine(f * t) + .57 * sine(1.55 * f * t)) * np.exp(-55 * t)
            a += .68 * self.noise(t, 750, 3200) * np.exp(-130 * t)
        else:
            a = (sine(t * 113 + 1.7 * (1 - np.exp(-44 * t))) + .13 * self.noise(t, 400, 3200))
            a *= np.exp(-t * 14)
        self.mix(beat, a * envelope(t, .00065, .018), gain, pan, .025 if kind == "kick" else .18)

    def master(self):
        # Circular convolution preserves ambience on both sides of the join.
        t = times(.86)
        for c in range(2):
            ir = self.noise(t, 300, 5200) * np.exp(-t * 7.8)
            ir[:820] = 0
            ir /= np.linalg.norm(ir)
            ir[round((.037 + .009 * c) * RATE)] += .58
            ir[round(self.beat * .75 * RATE)] += .55
            send = self.room[:, c] * .7 + self.room[:, 1 - c] * .3
            self.bus[:, c] += np.fft.irfft(np.fft.rfft(send) * np.fft.rfft(ir, N), N)
        mix = self.bus * self.duck[:, None]
        mix -= mix.mean(axis=0)
        mix = np.tanh(mix * (.235 / mix.std()))
        return mix / np.max(np.abs(mix)) * .78


def export(script, band):
    source = Path(script).resolve()
    root = source.parents[2]
    version = source.parent.name
    original = root / f"{root.name}-v1.mp4"
    final = root / f"{root.name}-{version}.mp4"
    wav = root / "assets" / version / "bgm.wav"
    if not original.is_file():
        raise FileNotFoundError(original)
    if final.exists() or wav.exists():
        raise FileExistsError("Preserve existing output and choose an unused revision.")
    wav.parent.mkdir(parents=True, exist_ok=True)
    audio = band.master()
    with wave.open(str(wav), "wb") as out:
        out.setparams((2, 2, RATE, N, "NONE", ""))
        out.writeframes(np.rint(audio * 32767).astype("<i2").tobytes())
    subprocess.run([
        "ffmpeg", "-v", "error", "-n", "-i", str(original), "-i", str(wav),
        "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy", "-c:a", "aac",
        "-b:a", "256k", "-movflags", "+faststart", str(final),
    ], check=True)
    check(root, version)


def check(root, version="v2"):
    original = root / f"{root.name}-v1.mp4"
    final = root / f"{root.name}-{version}.mp4"

    def video_hash(path):
        return subprocess.check_output([
            "ffmpeg", "-v", "error", "-i", str(path), "-map", "0:v:0", "-c:v", "copy",
            "-f", "hash", "-hash", "sha256", "-",
        ]).decode().strip()

    signature = video_hash(final)
    if signature != video_hash(original):
        raise ValueError("Video bitstream changed.")
    streams = json.loads(subprocess.check_output([
        "ffprobe", "-v", "error", "-show_entries",
        "stream=codec_name,duration,start_time,sample_rate,channels,nb_frames,width,height,avg_frame_rate",
        "-of", "json", str(final),
    ]))["streams"]
    v, a = streams
    if ((v["width"], v["height"], v["avg_frame_rate"], v["nb_frames"]) != (1080, 1080, "60/1", "900")
            or (a["codec_name"], a["sample_rate"], a["channels"]) != ("aac", str(RATE), 2)
            or any(float(s["start_time"]) != 0 or float(s["duration"]) != 15 for s in streams)):
        raise ValueError(streams)
    decoded = subprocess.check_output([
        "ffmpeg", "-v", "error", "-xerror", "-i", str(final), "-map", "0:a:0",
        "-t", "15", "-f", "f32le", "-",
    ])
    x = np.frombuffer(decoded, dtype="<f4").reshape(N, 2)
    edge = float(np.max(np.abs(x[-1] - x[0])))
    usual = float(np.percentile(np.abs(np.diff(x, axis=0)), 99.99))
    peak = float(np.max(np.abs(x)))
    report = dict(video=signature, streams=streams, peak=peak, wrap_delta=edge, p9999_delta=usual)
    print(report)
    if peak >= 1 or edge > usual:
        raise ValueError("Check clipping or seam.")
    dest = root / "analysis" / version
    dest.mkdir(exist_ok=True, parents=True)
    (dest / "audio.json").write_text(json.dumps(report, indent=2), encoding="utf8")
