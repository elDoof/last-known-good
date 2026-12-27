"""Synth voices. Every voice is voice(midi, dur_seconds, vel 0..1, rng) -> mono or stereo array.

Families: aged FM keys and bells, plucked strings, organs, choir, brass, bowed strings, basses,
leads and sound-card chip tones. Velocity changes brightness as well as level.
"""
import numpy as np
from dsp import SR, TAU, adsr, bp, crush, edges, fm, hp, karplus, lp, mtof, pulse, saw, secs, sine, svf, tvec


def _drift(rng, n, cents=4.0):
    """Slight random detune plus a slow wander: worn oscillators."""
    t = tvec(n)
    wander = np.sin(TAU * (rng.uniform(0.2, 0.7) * t + rng.random()))
    return 2 ** ((rng.normal(0, cents * 0.5) + wander * cents * 0.5) / 1200)


def _len(dur, tail):
    return secs(dur + tail)


def _stereo(left, right):
    return np.stack([left, right], axis=1)


# ---------------------------------------------------------------- keys
def ep(m, dur, vel, rng, tine=14.0, body=1.0, bright=1.0):
    """FM electric piano: soft sine body, tine partial that decays quickly, tremolo in stereo."""
    n, f0 = _len(dur, 0.45), mtof(m)
    t, f = tvec(n), f0 * _drift(rng, n, 3)
    key = np.clip((72 - m) / 36, -0.6, 1.0)
    env = adsr(n, dur, 0.002, 1.9 + key, 0.0, 0.14)
    idx = (0.35 + 1.5 * vel * vel) * np.exp(-t / (0.55 + 0.3 * key)) * bright
    main = fm(f, 1.0, idx * body, 0.0)
    warm = fm(f * 1.0016, 1.0, idx * 0.5, 0.1)
    hit = fm(f, tine, 0.9 * vel * np.exp(-t / 0.09) * bright, 0.0) * np.exp(-t / 0.22) * 0.22 * vel
    thump = sine(np.full(n, 92.0)) * np.exp(-t / 0.018) * 0.16 * vel
    y = (main * 0.55 + warm * 0.35 + hit + thump) * env * vel
    trem = 0.16 * np.sin(TAU * (4.6 * t + rng.random()))
    return edges(_stereo(y * (1 + trem), y * (1 - trem)), 0.001, 0.03)


def dx_glass(m, dur, vel, rng, tail=1.8):
    """Icy FM bell/pad attack: inharmonic modulators over a pure fundamental."""
    n, f0 = _len(dur, tail), mtof(m)
    t, f = tvec(n), f0 * _drift(rng, n, 2)
    long = adsr(n, dur + 0.2, 0.003, 1.6, 0.0, tail * 0.38)
    a = fm(f, 3.503, 1.5 * vel * np.exp(-t / 0.35)) * long
    b = fm(f * 2.001, 1.414, 0.8 * vel * np.exp(-t / 0.18)) * np.exp(-t / 0.5) * 0.35
    c = sine(f * 0.9985) * long * 0.4
    left, right = a * 0.5 + b * 0.8 + c, a * 0.42 + b * 0.5 + c * 1.1
    return edges(_stereo(left, right) * vel * 0.62, 0.001, 0.08)


def music_box(m, dur, vel, rng):
    """Clamped-bar modes, slightly out of tune per note (a worn comb)."""
    n, f0 = _len(dur, 1.4), mtof(m) * 2 ** (rng.normal(0, 5) / 1200)
    t = tvec(n)
    y = sum(a * np.sin(TAU * f0 * r * t) * np.exp(-t / d) for r, a, d in
            ((1, 0.8, 0.95), (2.0, 0.12, 0.5), (6.27, 0.16, 0.09), (9.8, 0.05, 0.04)) if f0 * r < 17000)
    tick = hp(rng.standard_normal(n), 3500) * np.exp(-t / 0.004) * 0.12
    return edges((y + tick) * vel * 0.7, 0.0006, 0.1)


def vibes(m, dur, vel, rng):
    """Vibraphone with a slow motor."""
    n, f0 = _len(dur, 1.1), mtof(m)
    t = tvec(n)
    env = adsr(n, dur, 0.002, 1.5, 0.0, 0.42)
    y = np.sin(TAU * f0 * t) * 0.75 + np.sin(TAU * f0 * 3.984 * t) * 0.2 * vel * np.exp(-t / 0.35)
    y += np.sin(TAU * f0 * 9.7 * t) * 0.07 * vel * np.exp(-t / 0.05) * (f0 * 9.7 < 17000)
    trem = 0.25 * np.sin(TAU * 5.1 * t + rng.random() * TAU)
    y = y * env * vel * 0.75
    return edges(_stereo(y * (1 + trem), y * (1 + 0.6 * trem)), 0.001, 0.06)


def marimba(m, dur, vel, rng):
    n, f0 = secs(0.9), mtof(m) * 2 ** (rng.normal(0, 3) / 1200)
    t = tvec(n)
    d = 0.32 * (60 / max(m, 36)) ** 1.2
    y = np.sin(TAU * f0 * t) * np.exp(-t / d) + 0.28 * vel * np.sin(TAU * f0 * 3.93 * t) * np.exp(-t / (d * 0.28))
    y += 0.1 * vel * np.sin(TAU * f0 * 9.2 * t) * np.exp(-t / 0.02)
    knock = bp(rng.standard_normal(n), 1100, 1.2) * np.exp(-t / 0.006) * 0.25
    return edges((y + knock) * vel * 0.75, 0.0008, 0.1)


def tack_piano(m, dur, vel, rng):
    """Neglected upright: three detuned inharmonic strings per note and a loud hammer."""
    n, f0 = _len(dur, 0.5), mtof(m)
    t = tvec(n)
    b = 0.00035 * 2 ** ((m - 60) / 14)
    out = np.zeros((n, 2))
    for s, cents in enumerate((-9, 1.5, 11)):
        det = 2 ** ((cents + rng.normal(0, 3)) / 1200)
        y = np.zeros(n)
        for k in range(1, 15):
            fk = f0 * det * k * np.sqrt(1 + b * k * k)
            if fk > 15000:
                break
            amp = abs(np.sin(np.pi * k * 0.13)) / k ** (1.25 - 0.45 * vel)
            y += amp * np.sin(TAU * fk * t + rng.random() * TAU) * np.exp(-t * (0.55 + 0.34 * k) * 2 ** ((m - 60) / 20))
        pan = (0.75, 0.5, 0.25)[s]
        out += y[:, None] * np.array([pan, 1 - pan])
    hammer = bp(rng.standard_normal(n), 2600, 1.0) * np.exp(-t / 0.007) * 0.35 * vel
    env = adsr(n, dur, 0.0012, 60, 1.0, 0.11)
    return edges((out + hammer[:, None]) * env[:, None] * vel * 0.85, 0.0006, 0.04)


# ---------------------------------------------------------------- strings
def pluck(m, dur, vel, rng, damp=0.32, decay=0.9965, pos=0.18, body=(220, 480), tail=0.5):
    """Karplus-Strong string: pick position comb plus two body resonances."""
    n, f0 = _len(dur, tail), mtof(m) * 2 ** (rng.normal(0, 3) / 1200)
    d = damp * (1 - 0.35 * vel)
    period = SR / f0 - d / (1 - d)  # the damping filter adds this much delay
    size = max(8, int(period))
    burst = rng.uniform(-1, 1, size)
    burst = lp(burst, 1800 + 9000 * vel)
    shift = max(1, int(size * pos))
    burst = burst - np.roll(burst, shift)
    y = karplus(burst, period, d, decay ** (1 + (60 - m) / 60), n)
    y = y - y.mean()
    colour = sum(bp(y, fb, 3.0) for fb in body) * 0.35 if body else 0
    env = adsr(n, dur, 0.0005, 99, 1.0, 0.07)
    return edges((y + colour) * env * vel * 0.8, 0.0004, 0.03)


def slide_guitar(m, dur, vel, rng, start=-2.0, glide=0.12):
    """Resonator slide: glides into pitch, then wide late vibrato. Built from a driven saw/pluck hybrid."""
    n = _len(dur, 0.35)
    t = tvec(n)
    bend = start * np.exp(-t / glide)
    vib = 0.28 * np.sin(TAU * 5.0 * t) * np.clip((t - 0.25) / 0.4, 0, 1)
    f = mtof(m + bend + vib)
    raw = 0.6 * saw(f, rng.random()) + 0.4 * pulse(f, 0.32, rng.random())
    cut = 500 + (2600 * vel + 600) * np.exp(-t / 0.5)
    y = lp(raw, cut, 1.1) + 0.5 * bp(raw, 680, 4) + 0.28 * bp(raw, 1450, 5)
    env = adsr(n, dur, 0.012, 1.3, 0.12, 0.12)
    return edges(np.tanh(y * 1.4) * env * vel * 0.5, 0.002, 0.04)


def bowed(m, dur, vel, rng, voices=5, cents=11, bright=1.0, attack=0.12):
    """Small worn string section."""
    n, f0 = _len(dur, 0.5), mtof(m)
    t = tvec(n)
    out = np.zeros((n, 2))
    for v in range(voices):
        spread = (v / max(voices - 1, 1) - 0.5) * 2
        vib = 1 + 0.0028 * np.sin(TAU * (rng.uniform(4.6, 5.9) * t + rng.random())) * np.clip(t / 0.5, 0, 1)
        y = saw(f0 * 2 ** (spread * cents / 1200) * _drift(rng, n, 4) * vib, rng.random())
        pan = 0.5 + 0.42 * spread
        out += y[:, None] * np.array([np.sqrt(1 - pan), np.sqrt(pan)])
    env = adsr(n, dur, attack, 3.0, 0.85, 0.22)
    cut = (700 + 2600 * vel * bright + f0) * (0.45 + 0.55 * np.clip(t / (attack * 2.2), 0, 1))
    y = np.stack([hp(lp(out[:, c], cut), 140) for c in range(2)], axis=1)
    return edges(y * env[:, None] * vel * 0.42 / np.sqrt(voices), 0.004, 0.06)


# ---------------------------------------------------------------- pads, organ, choir
def pad(m, dur, vel, rng, bright=1.0, attack=0.6, release=0.9, sub=0.25):
    """Warm detuned triangle/saw pad with a slow filter swell."""
    n, f0 = _len(dur, release * 2.2), mtof(m)
    t = tvec(n)
    chans = []
    for side in (-1, 1):
        y = sum(saw(f0 * 2 ** (side * c / 1200) * _drift(rng, n, 5), rng.random()) for c in (-7, 3, 12))
        y = y / 3 + sub * sine(f0 * 0.5 * _drift(rng, n, 3), rng.random())
        cut = f0 * 1.2 + (300 + 900 * vel) * bright * (1 + 0.5 * np.sin(TAU * (0.13 * t + rng.random())))
        chans.append(lp(lp(y, cut, 0.8), cut * 1.6))
    env = adsr(n, dur, attack, 5, 0.9, release * 0.5)
    return edges(_stereo(*chans) * env[:, None] * vel * 0.5, 0.01, 0.12)


def fm_pad(m, dur, vel, rng, attack=0.5, release=1.0, ratio=2.0):
    """Slow detuned FM: index breathes, two layers beat against each other."""
    n, f0 = _len(dur, release * 2), mtof(m)
    t = tvec(n)
    chans = []
    for side in (-1, 1):
        f = f0 * 2 ** (side * 5 / 1200) * _drift(rng, n, 5)
        idx = 0.55 + 0.45 * np.sin(TAU * (0.17 * t + rng.random())) + 0.7 * vel * np.exp(-t / 1.2)
        chans.append(fm(f, ratio, idx, rng.random()) * 0.6 + fm(f * 1.004, 1.0, idx * 0.7, rng.random()) * 0.4)
    env = adsr(n, dur, attack, 6, 0.85, release * 0.45)
    return edges(_stereo(*chans) * env[:, None] * vel * 0.42, 0.01, 0.12)


def organ(m, dur, vel, rng, bars=(0.7, 0.5, 1.0, 0.45, 0.25, 0.2, 0.1, 0.12), leslie=5.8, click=0.25):
    """Tonewheel organ. Drawbars at 16, 5 1/3, 8, 4, 2 2/3, 2, 1 3/5, 1."""
    n, f0 = _len(dur, 0.12), mtof(m)
    t = tvec(n)
    y = np.zeros(n)
    for r, a in zip((0.5, 1.4983, 1, 2, 2.9966, 4, 5.0397, 8), bars):
        if f0 * r < 14000:
            y += a * np.sin(TAU * f0 * r * t + rng.random() * TAU)
    env = adsr(n, dur, 0.006, 99, 1.0, 0.03)
    tick = hp(rng.standard_normal(n), 2200) * np.exp(-t / 0.003) * click
    ph = TAU * leslie * t + rng.random()
    y = np.tanh(y * 0.5) * env + tick * env
    return edges(_stereo(y * (1 + 0.22 * np.sin(ph)), y * (1 + 0.22 * np.cos(ph))) * vel * 0.42, 0.002, 0.03)


def pipe_organ(m, dur, vel, rng, ranks=((1, 0.8), (2, 0.55), (3, 0.24), (4, 0.34), (6, 0.12), (8, 0.13))):
    """Principal chorus with wind chiff; each rank has its own small mistuning."""
    n, f0 = _len(dur, 0.35), mtof(m)
    t = tvec(n)
    out = np.zeros((n, 2))
    for r, a in ranks:
        f = f0 * r * 2 ** (rng.normal(0, 3.5) / 1200)
        if f > 11000:
            continue
        for h, ha in ((1, 1), (2, 0.35), (3, 0.16), (4, 0.06)):
            if f * h < 14000:
                pan = 0.5 + 0.3 * np.sin(r * 2.1 + h)
                speak = 1 - np.exp(-t / (0.018 + 0.03 / r))
                out += (a * ha * speak * np.sin(TAU * f * h * t + rng.random() * TAU))[:, None] * np.array([pan, 1 - pan])
    chiff = bp(rng.standard_normal(n), min(f0 * 3, 6000), 3) * np.exp(-t / 0.04) * 0.5
    wind = 1 + 0.02 * np.sin(TAU * (0.7 * t + rng.random()))
    env = adsr(n, dur, 0.02, 99, 1.0, 0.11) * wind
    return edges((out + chiff[:, None]) * env[:, None] * vel * 0.34, 0.003, 0.06)


FORMANTS = {'aah': ((700, 1.0, 7), (1150, 0.6, 9), (2700, 0.2, 11)),
            'ooh': ((330, 1.0, 6), (800, 0.32, 8), (2400, 0.07, 10)),
            'mmh': ((260, 1.0, 5), (1100, 0.08, 8), (2200, 0.03, 9))}


def choir(m, dur, vel, rng, vowel='aah', singers=6, attack=0.28):
    """Formant-filtered detuned voices with breath. Reads as tape choir rather than people."""
    n, f0 = _len(dur, 0.8), mtof(m)
    t = tvec(n)
    chans = []
    for _ in range(2):
        src = np.zeros(n)
        for _ in range(singers // 2):
            vib = 1 + 0.005 * np.sin(TAU * (rng.uniform(4.4, 5.8) * t + rng.random())) * np.clip(t / 0.7, 0, 1)
            src += saw(f0 * 2 ** (rng.normal(0, 9) / 1200) * vib * _drift(rng, n, 6), rng.random())
        src = src / (singers // 2) + 0.12 * rng.standard_normal(n)
        y = sum(a * bp(src, fc * rng.uniform(0.96, 1.04), q) for fc, a, q in FORMANTS[vowel])
        chans.append(y + 0.25 * lp(src, f0 * 1.3))
    env = adsr(n, dur, attack, 6, 0.9, 0.24)
    y = _stereo(*chans)
    y = y / (np.sqrt((y ** 2).mean()) + 1e-9) * 0.2  # formants would otherwise make some notes shout
    return edges(np.tanh(y) * env[:, None] * vel, 0.01, 0.1)


# ---------------------------------------------------------------- brass and leads
def fm_brass(m, dur, vel, rng, bite=1.0):
    """FM horn: index follows the envelope, so louder is brighter."""
    n, f0 = _len(dur, 0.3), mtof(m)
    t = tvec(n)
    env = adsr(n, dur, 0.035, 0.35, 0.72, 0.075)
    scoop = 2 ** (-0.35 * np.exp(-t / 0.03) / 12)
    vib = 1 + 0.004 * np.sin(TAU * 5.2 * t) * np.clip((t - 0.35) / 0.4, 0, 1)
    chans = []
    for side in (-1, 1):
        f = f0 * scoop * vib * 2 ** (side * 4 / 1200) * _drift(rng, n, 3)
        chans.append(fm(f, 1.0, env * (0.8 + 2.6 * vel) * bite, 0, 0.4) * 0.7 + fm(f, 2.0, env * vel * bite, 0.2) * 0.3)
    return edges(_stereo(*chans) * env[:, None] * vel * 0.52, 0.002, 0.04)


def reed(m, dur, vel, rng):
    """Clarinet-like lead (odd harmonics) with breath and late vibrato."""
    n, f0 = _len(dur, 0.18), mtof(m)
    t = tvec(n)
    vib = 1 + 0.0045 * np.sin(TAU * 4.9 * t) * np.clip((t - 0.3) / 0.5, 0, 1)
    f = f0 * vib * _drift(rng, n, 3) * 2 ** (-0.25 * np.exp(-t / 0.025) / 12)
    env = adsr(n, dur, 0.04, 1.4, 0.75, 0.055)
    body = fm(f, 2.0, 0.55 + 0.9 * vel * env, 0.25)
    breath = bp(rng.standard_normal(n), min(f0 * 2.5, 7000), 1.4) * 0.05
    return edges(lp((body + breath), 900 + 3800 * vel) * env * vel * 0.6, 0.003, 0.03)


def theremin(m, dur, vel, rng, start=0.0, glide=0.07):
    """Line-tone lead: near-sine with slow portamento. `start` = semitones to slide from."""
    n = _len(dur, 0.4)
    t = tvec(n)
    vib = 0.22 * np.sin(TAU * 5.4 * t) * np.clip((t - 0.2) / 0.5, 0, 1)
    f = mtof(m + start * np.exp(-t / glide) + vib)
    env = adsr(n, dur, 0.06, 3, 0.85, 0.13)
    return edges(fm(f, 1.0, np.full(n, 0.35 + 0.4 * vel)) * env * vel * 0.55, 0.004, 0.06)


def lead_saw(m, dur, vel, rng, detune=9, cut=3200, q=1.2):
    """Two-oscillator mono lead for boss themes."""
    n, f0 = _len(dur, 0.25), mtof(m)
    t = tvec(n)
    vib = 1 + 0.005 * np.sin(TAU * 5.6 * t) * np.clip((t - 0.18) / 0.3, 0, 1)
    f = f0 * vib * 2 ** (-0.5 * np.exp(-t / 0.018) / 12)
    a = saw(f * 2 ** (detune / 1200), rng.random()) + saw(f * 2 ** (-detune / 1200), rng.random())
    b = pulse(f, 0.5 + 0.2 * np.sin(rng.random() * TAU), rng.random()) * 0.6
    env = adsr(n, dur, 0.006, 0.7, 0.65, 0.07)
    y = lp(a + b, (500 + cut * (0.4 + 0.6 * vel)) * (0.55 + 0.45 * np.exp(-t / 0.25)) + f0, q)
    return edges(np.tanh(y * 0.8) * env * vel * 0.45, 0.001, 0.03)


def chip(m, dur, vel, rng, width=0.25, bits=5, rate=16000):
    """Sound-card pulse tone, low bit depth."""
    n, f0 = _len(dur, 0.05), mtof(m)
    t = tvec(n)
    y = pulse(np.full(n, f0), width, 0.0) * adsr(n, dur, 0.001, 0.25, 0.4, 0.015)
    return edges(lp(crush(y * 0.8, bits, rate), 6500) * vel * 0.36, 0.001, 0.01)


def lute(m, dur, vel, rng):
    """The keygen bard: a plucked string through a cheap converter."""
    y = pluck(m, dur, vel, rng, damp=0.18, decay=0.994, pos=0.1, body=(300, 900), tail=0.4)
    return edges(0.65 * y + 0.35 * crush(np.clip(y, -1, 1), 6, 11025), 0.0005, 0.03)


# ---------------------------------------------------------------- bass
def round_bass(m, dur, vel, rng):
    """Upright-ish: plucked string with a sine underneath."""
    n = _len(dur, 0.2)
    t, f0 = tvec(n), mtof(m)
    s = pluck(m, dur, vel, rng, damp=0.62, decay=0.992, pos=0.3, body=(110, 260), tail=0.2)
    s = np.pad(s, (0, max(0, n - len(s))))[:n]
    env = adsr(n, dur, 0.004, 0.7, 0.25, 0.05)
    low = np.sin(TAU * f0 * t) + 0.3 * np.sin(TAU * 2 * f0 * t) * np.exp(-t / 0.25)
    return edges((0.55 * lp(s, 2200) + 0.6 * low * env) * vel * 0.9, 0.001, 0.02)


def fm_bass(m, dur, vel, rng, growl=1.0):
    """Tight FM bass: audible on small speakers through its second and third harmonics."""
    n, f0 = _len(dur, 0.12), mtof(m)
    t = tvec(n)
    f = np.full(n, f0) * (1 + 0.5 * np.exp(-t / 0.006))
    idx = growl * (0.5 + 2.4 * vel) * np.exp(-t / 0.16) + 0.35
    env = adsr(n, dur, 0.002, 0.55, 0.5, 0.03)
    return edges((fm(f, 1.0, idx, 0, 0.5) * 0.75 + np.sin(TAU * f0 * t) * 0.4) * env * vel * 0.8, 0.001, 0.015)


def acid_bass(m, dur, vel, rng, cut=900, q=3.2, sweep=0.12, wave=0.5):
    """Resonant saw/square with a fast filter envelope."""
    n, f0 = _len(dur, 0.1), mtof(m)
    t = tvec(n)
    f = np.full(n, f0)
    raw = wave * saw(f, rng.random()) + (1 - wave) * pulse(f, 0.46, 0.0) * 0.8
    c = 90 + f0 + cut * (0.35 + 1.5 * vel) * np.exp(-t / sweep)
    y = svf(svf(raw, c, q * 0.6, 0), c * 1.15, 0.8, 0) + 0.5 * np.sin(TAU * f0 * t)
    env = adsr(n, dur, 0.002, 0.9, 0.55, 0.02)
    return edges(np.tanh(y * 1.3) * env * vel * 0.62, 0.001, 0.012)


def sub_bass(m, dur, vel, rng):
    n, f0 = _len(dur, 0.2), mtof(m)
    t = tvec(n)
    y = np.sin(TAU * f0 * t) + 0.22 * np.sin(TAU * 2 * f0 * t) + 0.1 * np.sin(TAU * 3 * f0 * t)
    return edges(np.tanh(y * 1.2) * adsr(n, dur, 0.015, 3, 0.8, 0.06) * vel * 0.6, 0.004, 0.03)


def tuba(m, dur, vel, rng):
    """Junk-heap tuba: slow FM with a spit of air."""
    n, f0 = _len(dur, 0.15), mtof(m)
    t = tvec(n)
    env = adsr(n, dur, 0.03, 0.4, 0.55, 0.05)
    y = fm(f0 * _drift(rng, n, 6), 1.0, env * (0.7 + 1.6 * vel), 0, 0.3)
    air = bp(rng.standard_normal(n), 420, 1.2) * np.exp(-t / 0.05) * 0.14
    return edges((y + air) * env * vel * 0.68, 0.003, 0.02)
