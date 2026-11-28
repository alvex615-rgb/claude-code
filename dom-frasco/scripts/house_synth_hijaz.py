"""Original royalty-free house loop, synthesised from scratch (no samples).

usage: house_synth.py <out.wav> <seconds>
"""
import sys
import wave

import numpy as np

out, seconds = sys.argv[1], float(sys.argv[2])
SR, BPM = 44100, 124
beat = 60 / BPM
bar = beat * 4
n = int(seconds * SR)
mix = np.zeros((n, 2))
rng = np.random.default_rng(7)


def place(sig, t, pan=0.0, gain=1.0):
    i = int(t * SR)
    if i >= n:
        return
    sig = sig[: n - i] * gain
    mix[i:i + len(sig), 0] += sig * (1 - max(pan, 0))
    mix[i:i + len(sig), 1] += sig * (1 + min(pan, 0))


def env(length, a=0.002, d=0.2):
    t = np.arange(int(length * SR)) / SR
    return np.minimum(t / a, 1) * np.exp(-t / d)


def kick():
    t = np.arange(int(0.35 * SR)) / SR
    f = 48 + 110 * np.exp(-t / 0.035)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.16) * 0.95


def noise_hit(length, decay, hp=0.9):
    x = rng.standard_normal(int(length * SR))
    x = x - hp * np.concatenate([[0], x[:-1]])  # crude high-pass
    return x * env(length, 0.001, decay)


def clap():
    s = np.zeros(int(0.25 * SR))
    for k, off in enumerate([0, 0.011, 0.022]):
        h = noise_hit(0.2, 0.05 if k < 2 else 0.12, 0.6) * 0.5
        i = int(off * SR)
        s[i:i + len(h)] += h[: len(s) - i]
    return s


def saw(freq, length, detune=(0.0,)):
    t = np.arange(int(length * SR)) / SR
    return sum(2 * ((t * freq * (1 + d)) % 1) - 1 for d in detune) / len(detune)


def lowpass(x, a):
    y = np.empty_like(x)
    acc = 0.0
    for i, v in enumerate(x):
        acc += a * (v - acc)
        y[i] = acc
    return y


def note(midi):
    return 440 * 2 ** ((midi - 69) / 12)


KICK, CLAP = kick(), clap()
HAT_C, HAT_O = noise_hit(0.05, 0.012), noise_hit(0.22, 0.06)
# Am - F - C - G, two bars each
PROG = [(52, [52, 56, 59]), (53, [53, 57, 60]), (52, [52, 56, 59]), (50, [50, 53, 57])]
HIJAZ = [64, 65, 68, 69, 71, 72, 74, 76]   # E F G# A B C D E


def pluck(midi, length=0.28):
    t = np.arange(int(length * SR)) / SR
    f = note(midi)
    s = np.sin(2 * np.pi * f * t) + 0.35 * np.sin(4 * np.pi * f * t) + 0.12 * np.sin(6 * np.pi * f * t)
    return s * np.exp(-t / 0.09) * np.minimum(t / 0.003, 1)


PLUCKS = {m: pluck(m) for m in HIJAZ}
PHRASES = [[0, 1, 2, 3, 2, 1, 0, 1], [3, 4, 5, 4, 3, 2, 1, 2], [0, 2, 3, 4, 5, 6, 5, 4], [4, 3, 2, 1, 2, 1, 0, 0]]
stab_cache, bass_cache = {}, {}

bars = int(seconds / bar) + 1
for b in range(bars):
    t0 = b * bar
    root, chord = PROG[(b // 2) % 4]
    intro = b < 4
    outro = t0 > seconds - 4 * bar
    for k in range(4):
        tb = t0 + k * beat
        place(KICK, tb, gain=0.9)
        place(HAT_C, tb + beat / 4, pan=0.3, gain=0.18)
        place(HAT_C, tb + 3 * beat / 4, pan=-0.3, gain=0.14)
        if not intro:
            place(HAT_O, tb + beat / 2, pan=0.15, gain=0.22)
            if k in (1, 3):
                place(CLAP, tb, gain=0.45)
    if intro:
        continue
    # off-beat bass
    if root not in bass_cache:
        bs = lowpass(saw(note(root - 12), beat * 0.45, (0, 0.004)), 0.06)
        bass_cache[root] = bs * env(beat * 0.45, 0.004, 0.18)
    for k in range(4):
        place(bass_cache[root], t0 + k * beat + beat / 2, gain=0.55)
    # hijaz lead: eighth-note phrase, every other bar
    if not outro and b % 2 == 0:
        for k, step in enumerate(PHRASES[(b // 2) % 4]):
            place(PLUCKS[HIJAZ[step]], t0 + k * beat / 2, pan=0.25 if k % 2 else -0.25, gain=0.2)
    # chord stabs on the "and" of 2 and 4 (skip during the outro)
    if outro:
        continue
    key = tuple(chord)
    if key not in stab_cache:
        st = sum(saw(note(m), 0.32, (-0.006, 0, 0.006)) for m in chord) / len(chord)
        stab_cache[key] = lowpass(st, 0.18) * env(0.32, 0.003, 0.11)
    for k in (1, 3):
        place(stab_cache[key], t0 + k * beat + beat / 2, pan=-0.2, gain=0.42)
        place(stab_cache[key], t0 + k * beat + beat / 2 + 0.012, pan=0.2, gain=0.3)

# fade in / out, normalise to about -1 dBFS peak
fade = np.ones(n)
fi, fo = int(1.0 * SR), int(3.0 * SR)
fade[:fi] = np.linspace(0, 1, fi)
fade[-fo:] = np.linspace(1, 0, fo)
mix *= fade[:, None]
mix /= np.max(np.abs(mix)) / 0.89
pcm = (mix * 32767).astype("<i2")
with wave.open(out, "wb") as w:
    w.setnchannels(2)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes(pcm.tobytes())
print("wrote", out, round(seconds, 2), "s")
