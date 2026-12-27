"""Percussion. Machine recordings sit on top of synthesised bodies, so the groove is made of hardware.

hit(name, vel, rng) -> mono or stereo array.
"""
import numpy as np
from dsp import TAU, bp, crush, edges, hp, lp, secs, tanh_drive, tvec
from samples import smp


def _mix(*parts):
    n = max(len(p) for p in parts)
    return sum(np.pad(p, (0, n - len(p))) for p in parts)


def _boom(f_start, f_end, sweep, decay, length=0.5):
    t = tvec(secs(length))
    f = f_end + (f_start - f_end) * np.exp(-t / sweep)
    return np.sin(TAU * np.cumsum(f) / 44100) * np.exp(-t / decay)


def _noise(rng, length, decay, lo, hi):
    t = tvec(secs(length))
    return lp(hp(rng.standard_normal(len(t)), lo), hi) * np.exp(-t / decay) * 0.5


# --- kicks
def kick_round(v, rng):
    return _mix(_boom(150, 50, 0.028, 0.16) * 0.95, smp('metalwood/wood_hammer_02', hi=3000, dur=0.1) * 0.25 * v)


def kick_hard(v, rng):
    body = np.tanh(_boom(240, 48, 0.02, 0.15) * (1.6 + v)) * 0.8
    return _mix(body, smp('breaking/bfh1_metal_hit_05', dur=0.12, hi=5000) * 0.3 * v)


def kick_stomp(v, rng):
    return _mix(_boom(120, 44, 0.035, 0.2) * 0.8, smp('cc100a/slam_02', dur=0.25, hi=2500) * 0.45)


def kick_808(v, rng):
    return np.tanh(_boom(170, 41, 0.03, 0.42, 1.1) * 1.5) * 0.75


# --- snares and claps
def snare_relay(v, rng):
    """Circuit breaker over a tight noise snare."""
    body = _boom(290, 185, 0.012, 0.05, 0.2) * 0.45
    return _mix(body, _noise(rng, 0.25, 0.055, 1500, 9000) * 0.55 * v, smp('breaker/switch_on', dur=0.2) * 0.6)


def snare_sheet(v, rng):
    body = _boom(240, 160, 0.015, 0.07, 0.25) * 0.5
    return _mix(body, smp('metalwood/metal_sheet_04', dur=0.3, lo=250) * 0.6, _noise(rng, 0.3, 0.08, 1200, 8000) * 0.4 * v)


def snare_fat(v, rng):
    body = np.tanh(_boom(260, 172, 0.014, 0.09, 0.3) * 1.4) * 0.5
    return _mix(body, _noise(rng, 0.4, 0.11, 900, 9500) * 0.75, smp('cc100a/slam_07', dur=0.3, lo=300) * 0.35)


def brush(v, rng):
    t = tvec(secs(0.22))
    return lp(hp(rng.standard_normal(len(t)), 1800), 7000) * np.exp(-((t - 0.03) / 0.05) ** 2) * 0.35


def rim_key(v, rng):
    return _mix(smp(f'keyboard/keypress-0{rng.integers(10, 33)}', dur=0.12, lo=500) * 0.6, _boom(900, 820, 0.01, 0.012, 0.06) * 0.3)


def clap_cards(v, rng):
    out = np.zeros(secs(0.35))
    for at, g in ((0, 0.6), (0.011, 0.7), (0.023, 1.0)):
        c = smp(f'kcasino/chips-collide-{rng.integers(1, 5)}', dur=0.15, lo=700, hi=8000) * g
        i = secs(at)
        out[i:i + len(c)] += c
    return out * 0.5 + _noise(rng, 0.35, 0.07, 1000, 6500) * 0.3


# --- hats and ticks
def hat_key(v, rng):
    return smp(f'keyboard/keypress-0{rng.integers(10, 33)}', pitch=5, dur=0.07, lo=2500) * 0.55


def hat_noise(v, rng):
    return _noise(rng, 0.07, 0.014 + 0.012 * v, 6500, 13500) * 0.75


def hat_open(v, rng):
    return _noise(rng, 0.35, 0.09, 5500, 13000) * 0.6


def tick_relay(v, rng):
    return smp(('breaker/switch_off', 'kui/switch12', 'kui/switch7')[rng.integers(0, 3)], dur=0.06, lo=900) * 0.5


def shaker_dice(v, rng):
    return smp('kcasino/dice-shake-1', start=0.3 + 0.11 * rng.integers(0, 6), dur=0.1, lo=2000, fade=0.05) * 0.4


def ride_glass(v, rng):
    t = tvec(secs(0.7))
    y = sum(np.sin(TAU * f * t + rng.random() * 6) * a for f, a in ((3110, .3), (4367, .3), (5703, .25), (7411, .2), (8950, .12)))
    return edges(y * np.exp(-t / 0.16) * 0.3 + _noise(rng, 0.7, 0.04, 5000, 12000) * 0.2, 0.0005, 0.05)


# --- machine colour
def clank(v, rng):
    return smp(('mech/clank1', 'metalimp/clink3', 'metalwood/metal_hit_01')[rng.integers(0, 3)], dur=0.4, lo=300) * 0.5


def anvil(v, rng):
    return smp('metalimp/bing1', dur=0.7, pitch=-3) * 0.5


def floppy(v, rng):
    return smp(f'amiga/floppy_access{rng.integers(1, 7)}', dur=0.45, lo=200) * 0.45


def typewriter(v, rng):
    return smp(f'typewriter/typewriter{rng.integers(1, 8)}', dur=0.14, lo=400) * 0.45


def carriage(v, rng):
    return smp('typewriter/typewriter5', lo=300) * 0.5


def chain(v, rng):
    return smp(f'metalwood/keys_0{rng.integers(1, 7)}', dur=0.3, lo=900) * 0.35


def barrel(v, rng):
    return _mix(smp('metalwood/metal_slam_01', dur=0.5, hi=2500) * 0.5, _boom(130, 74, 0.03, 0.12, 0.4) * 0.5)


def tom(v, rng, f=95):
    return _mix(_boom(f * 1.7, f, 0.04, 0.15, 0.5) * 0.42, smp('metalwood/wood_hit_08', dur=0.12, hi=2500) * 0.25)


def tom_hi(v, rng):
    return tom(v, rng, 150)


def steam(v, rng):
    return smp('steam/steam_hisses_-_Marker_#2', dur=0.6, lo=1500, hi=9000, fade=0.3) * 0.3


def pump(v, rng):
    return _mix(smp('cc100a/machine_03', dur=0.35, hi=900) * 0.5, _boom(75, 52, 0.05, 0.12, 0.4) * 0.6)


def drip(v, rng):
    t = tvec(secs(0.25))
    f = 900 + 900 * (1 - np.exp(-t / 0.03)) * rng.uniform(0.8, 1.3)
    return edges(np.sin(TAU * np.cumsum(f) / 44100) * np.exp(-t / 0.035) * 0.4, 0.001, 0.02)


def gong(v, rng):
    return smp('cc100a/gong_01', pitch=-7, fade=0.4) * 0.6


def boom_low(v, rng):
    return _mix(_boom(90, 33, 0.09, 0.55, 1.8) * 0.8, smp('kscifi/lowFrequency_explosion_000', dur=1.6, fade=0.6) * 0.4)


def crash_junk(v, rng):
    y = _mix(smp('metalwood/metal_falling_01', fade=0.5, lo=400) * 0.4, _noise(rng, 1.6, 0.4, 3500, 12000) * 0.35)
    return y


def crash_glass(v, rng):
    return _mix(smp('breaking/bfh1_glass_breaking_06', lo=1000, fade=0.3) * 0.3, _noise(rng, 1.8, 0.45, 4500, 13000) * 0.3)


def break_kick(v, rng):
    return crush(tanh_drive(_mix(_boom(170, 62, 0.02, 0.09, 0.25), _noise(rng, 0.1, 0.012, 1500, 7000) * 0.5), 1.8), 8, 15000) * 0.75


def break_snare(v, rng):
    y = _mix(_boom(330, 205, 0.01, 0.06, 0.25) * 0.6, _noise(rng, 0.25, 0.07, 1100, 7500))
    return crush(tanh_drive(y, 1.6), 8, 15000) * 0.62


def break_hat(v, rng):
    return crush(_noise(rng, 0.09, 0.022, 4500, 7300), 7, 15000) * 0.8


def zap_mod(v, rng):
    """Modem chirp used as a fill."""
    t = tvec(secs(0.11))
    f = np.where((t * 90).astype(int) % 2 == 0, 1200, 2200)
    return edges(crush(np.sin(TAU * np.cumsum(f) / 44100), 5, 11025) * 0.25, 0.002, 0.02)


def ring_bell(v, rng):
    return bp(smp('cc100a/bell_01', pitch=-5), 1800, 0.8) * 0.9


KIT = {k: f for k, f in globals().items() if callable(f) and getattr(f, '__module__', '') == __name__
       and not k.startswith('_')}


def hit(name, vel, rng):
    y = KIT[name](vel, rng)
    return y * vel * rng.uniform(0.94, 1.04)
