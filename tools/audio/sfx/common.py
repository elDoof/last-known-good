"""Building blocks shared by the sound effect recipes.

A recipe is fn(v, rng) -> mono or stereo array, where v is the variation number from 0.
Register with @sfx(category, variations, pitch_var).
"""
import numpy as np
from scipy.signal import fftconvolve

from dsp import SR, TAU, bp, crush, edges, hp, lp, make_ir, mtof, saw, secs, svf, tanh_drive, tvec
from samples import smp  # noqa: F401  (re-exported for recipes)

# category -> (loudness target in LUFS over the loudest 400 ms, mixer bus)
CATEGORIES = {
    'hover': (-32, 'UI'), 'ui': (-25, 'UI'), 'type': (-29, 'UI'), 'notify': (-20, 'UI'), 'stinger': (-16, 'UI'),
    'card': (-22, 'SFX'), 'card_soft': (-27, 'SFX'), 'status': (-20, 'SFX'), 'guard': (-18, 'SFX'),
    'hit': (-16, 'SFX'), 'heavy': (-13.5, 'SFX'), 'machine': (-20, 'SFX'), 'big': (-12.5, 'SFX'),
}
RECIPES = {}


def sfx(category, variations=1, pitch_var=0.0):
    def add(fn):
        RECIPES[fn.__name__] = (fn, category, variations, pitch_var)
        return fn
    return add


def layers(*parts, tail=0.0):
    """parts: (array, start seconds, gain). Mono stays mono unless any layer is stereo."""
    stereo = any(p[0].ndim > 1 for p in parts)
    n = max(secs(at) + len(y) if at else len(y) for y, at, _ in parts) + (secs(tail) if tail else 0)
    out = np.zeros((n, 2) if stereo else n)
    for y, at, gain in parts:
        i = secs(at) if at else 0
        y = np.repeat(y[:, None], 2, axis=1) if stereo and y.ndim == 1 else y
        out[i:i + len(y)] += y * gain
    return out


def sweep(f0, f1, length, decay=None, curve=1.0, shape='sine', drive=0.0):
    """Pitch glide from f0 to f1 (exponential), optional decay."""
    t = tvec(secs(length))
    f = f0 * (f1 / f0) ** ((t / length) ** curve)
    y = np.sin(TAU * np.cumsum(f) / SR) if shape == 'sine' else saw(f, 0.0)
    if decay:
        y = y * np.exp(-t / decay)
    return edges(tanh_drive(y, drive) if drive else y, 0.001, min(0.02, length / 4))


def thump(f0=160, f1=48, sweep_t=0.03, decay=0.12, length=0.45, drive=0.0):
    t = tvec(secs(length))
    y = np.sin(TAU * np.cumsum(f1 + (f0 - f1) * np.exp(-t / sweep_t)) / SR) * np.exp(-t / decay)
    return edges(tanh_drive(y, drive) if drive else y, 0.0006, 0.03)


def burst(rng, length, decay, lo=300, hi=9000, attack=0.0005):
    t = tvec(secs(length))
    y = lp(hp(rng.standard_normal(len(t)), lo), hi) * np.exp(-t / decay) * (1 - np.exp(-t / attack))
    return edges(y * 0.4, 0.0005, min(0.02, length / 4))


def whoosh(rng, length, f0, f1, q=1.4, peak=0.5):
    """Band-passed air that swells and fades."""
    t = tvec(secs(length))
    x = t / length
    env = np.sin(np.pi * np.clip(x ** (np.log(0.5) / np.log(peak)), 0, 1)) ** 2
    return svf(rng.standard_normal(len(t)), f0 * (f1 / f0) ** x, q, 1) * env * 0.5


def beep(m, length, wave='sine', decay=None, bits=0, vib=0.0):
    t = tvec(secs(length))
    f = np.full(len(t), float(mtof(m))) * (1 + vib * np.sin(TAU * 6 * t))
    y = np.sin(TAU * np.cumsum(f) / SR)
    if wave == 'square':
        y = lp(np.sign(y) * 0.6, min(6000, mtof(m) * 7))
    elif wave == 'fm':
        y = np.sin(TAU * np.cumsum(f) / SR + 1.6 * np.exp(-t / 0.08) * np.sin(TAU * 2.01 * np.cumsum(f) / SR))
    if decay:
        y = y * np.exp(-t / decay)
    if bits:
        y = lp(crush(y * 0.9, bits, 16000), 7000)
    return edges(y, 0.002, min(0.03, length / 3))


def bell(m, decay=0.5, ratio=3.5, index=1.4, length=None):
    t = tvec(secs(length or decay * 4))
    ph = TAU * mtof(m) * t
    return edges(np.sin(ph + index * np.exp(-t / (decay * 0.3)) * np.sin(ph * ratio)) * np.exp(-t / decay), 0.001, 0.05)


def motif(notes, step, voice, gains=None):
    """Lay a melodic fragment out in time."""
    return layers(*((voice(m), i * step if np.isscalar(step) else step[i], 1.0 if gains is None else gains[i])
                    for i, m in enumerate(notes)))


def hum(length, f=60, rng=None, harmonics=(1, 0.6, 0.35, 0.3, 0.12, 0.2)):
    """Transformer hum: mains and its harmonics with a slow beat."""
    t = tvec(secs(length))
    y = sum(a * np.sin(TAU * f * (k + 1) * t + k) for k, a in enumerate(harmonics))
    return y * (1 + 0.15 * np.sin(TAU * 3.1 * t)) * 0.4


def crackle(rng, length, rate=60, lo=1500, hi=12000):
    """Random electrical ticks."""
    n = secs(length)
    y = np.zeros(n)
    for at in rng.integers(0, max(n - 200, 1), int(rate * length)):
        y[at:at + 60] += rng.standard_normal(min(60, n - at)) * np.exp(-np.arange(min(60, n - at)) / 14) * rng.uniform(0.2, 1)
    return lp(hp(y, lo), hi)


def modem(rng, length, seed_tones=(1200, 2200), baud=60, bits=6):
    t = tvec(secs(length))
    sym = rng.integers(0, len(seed_tones), int(length * baud) + 2)
    f = np.array(seed_tones, float)[sym[(t * baud).astype(int)]]
    return edges(crush(np.sin(TAU * np.cumsum(f) / SR), bits, 11025) * 0.6, 0.003, 0.01)


def stutter(y, slice_s, repeats, decay=0.85):
    """Repeat the first slice: a buffer under-run."""
    s = edges(y[: secs(slice_s)], 0.001, 0.002)
    return np.concatenate([s * decay ** k for k in range(repeats)])


def tape(y, start=1.0, end=1.0, curve=1.0):
    """Play back while speed moves from start to end."""
    n = int(len(y) / ((start + end) / 2) * 1.15)
    speed = start + (end - start) * np.linspace(0, 1, n) ** curve
    pos = np.cumsum(np.maximum(speed, 0.02))
    pos = pos[pos < len(y) - 1]
    if y.ndim == 1:
        return np.interp(pos, np.arange(len(y)), y)
    return np.stack([np.interp(pos, np.arange(len(y)), y[:, c]) for c in range(y.shape[1])], axis=1)


_IRS = {}


def room(y, wet=0.2, rt=0.5, bright=6000, size=0.6, pre=0.008):
    """Linear reverb with its own tail, stereo out."""
    key = (rt, bright, size, pre)
    if key not in _IRS:
        _IRS[key] = make_ir(rt, rt * 0.6, size, pre, bright=bright, seed=int(rt * 100))
    ir = _IRS[key]
    st = np.repeat(y[:, None], 2, axis=1) if y.ndim == 1 else y
    tail = np.stack([fftconvolve(hp(st[:, c], 150), ir[:, c]) for c in range(2)], axis=1)
    tail[: len(st)] = tail[: len(st)] * wet + st
    tail[len(st):] *= wet
    return edges(tail, 0.0004, 0.08)


def widen(y, ms=9, amount=0.5):
    """Haas-style width from a mono source, mono-safe because the delayed copy is quiet."""
    d = secs(ms / 1000)
    pad = np.concatenate([y, np.zeros(d)])
    late = np.concatenate([np.zeros(d), y]) * amount
    return np.stack([pad + 0.3 * late, pad * 0.8 + late], axis=1)


__all__ = [n for n in dir() if not n.startswith('_')]
