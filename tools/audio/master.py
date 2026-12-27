"""Loudness, tonal balance and limiting. Shared by music and sound effects."""
import warnings

import numpy as np
import pyloudnorm
import soundfile as sf
from scipy import fft as sfft

from dsp import SR, db, limit_gain, true_peak

_METER = pyloudnorm.Meter(SR)

# Long-term spectrum of well-balanced records: 1/3-octave level relative to 100 Hz.
TARGET_HZ = np.array([40, 63, 100, 160, 250, 400, 630, 1000, 1600, 2500, 4000, 6300, 10000, 16000])
TARGET_DB = np.array([-4, -0.5, 0, -1.5, -4, -6, -7.5, -9, -11, -13.5, -16.5, -20, -25, -34])


def loudness(x):
    """Integrated LUFS (gated). Very short or silent audio returns a floor value."""
    y = np.asarray(x)
    if len(y) < int(0.45 * SR):
        y = np.concatenate([y, np.zeros((int(0.45 * SR) - len(y),) + y.shape[1:])])
    with warnings.catch_warnings():
        warnings.simplefilter('ignore')
        v = _METER.integrated_loudness(y)
    return float(v) if np.isfinite(v) else -99.0


def third_octaves(x):
    """1/3-octave band levels in dB at TARGET_HZ."""
    mono = x if x.ndim == 1 else x.mean(axis=1)
    p = np.abs(sfft.rfft(mono)) ** 2
    f = sfft.rfftfreq(len(mono), 1 / SR)
    lo, hi = TARGET_HZ * 2 ** (-1 / 6), TARGET_HZ * 2 ** (1 / 6)
    return np.array([10 * np.log10(p[(f >= a) & (f < b)].sum() + 1e-20) for a, b in zip(lo, hi)])


def balance(x, strength=0.75, max_db=6.5):
    """Gentle broad EQ toward TARGET_DB. Circular, so it is loop-safe."""
    diff = TARGET_DB - third_octaves(x)
    diff = diff - np.median(diff[2:11])
    smooth = np.convolve(np.pad(diff, 1, mode='edge'), [0.25, 0.5, 0.25], mode='valid')
    fizz = (TARGET_HZ > 6000) & (smooth < 0)  # hiss and hats above 6 kHz tire the ear: correct them fully
    gain = np.clip(smooth * np.where(fizz, 1.0, strength), np.where(fizz, -10, -max_db), max_db)
    f = sfft.rfftfreq(len(x), 1 / SR)
    curve = np.interp(np.log2(np.maximum(f, 1)), np.log2(TARGET_HZ), gain)
    curve = np.where(f < 24, -40, curve)  # clears DC and rumble
    return sfft.irfft(sfft.rfft(x, axis=0) * db(curve)[:, None], len(x), axis=0)


def limit(x, ceiling_db, base=None):
    return x * limit_gain(x, db(ceiling_db), base)[:, None]


def to_lufs(x, target, ceiling_db=-1.6):
    """Set loudness, then limit; repeat because limiting takes a little level away."""
    y = x * db(target - loudness(x))
    for _ in range(3):
        out = limit(y, ceiling_db)
        miss = target - loudness(out)
        if abs(miss) < 0.1:
            break
        y = y * db(miss)
    return out


def master_stems(calm, combat, calm_lufs=-19.0, mix_lufs=-16.2, ceiling_db=-1.7):
    """Combat is fitted on top of calm: the pair hits `mix_lufs` and the sum never clips."""
    calm = to_lufs(balance(calm), calm_lufs, -3.0)
    combat = balance(combat, 0.65)
    combat = combat * db(calm_lufs - loudness(combat))
    lo, hi = -14.0, 14.0
    for _ in range(9):
        mid = (lo + hi) / 2
        fitted = limit(combat * db(mid), ceiling_db, base=calm)
        lo, hi = (mid, hi) if loudness(calm + fitted) < mix_lufs else (lo, mid)
    return calm, fitted


def write_ogg(path, x, quality=0.5):
    """Vorbis in blocks (libsndfile can overflow its stack on one huge write)."""
    data = np.asarray(x, dtype=np.float32)
    ch = 1 if data.ndim == 1 else data.shape[1]
    with sf.SoundFile(path, 'w', SR, ch, format='OGG', subtype='VORBIS', compression_level=1 - quality) as f:
        for i in range(0, len(data), 4096):
            f.write(data[i:i + 4096])


def report(x):
    return {'lufs': round(loudness(x), 2), 'tp_db': round(20 * np.log10(true_peak(x) + 1e-12), 2)}
