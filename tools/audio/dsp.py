"""DSP primitives for LAST KNOWN GOOD.

Two families:
  * per-voice code (numba loops) used while rendering a single note;
  * "circular" code, which treats a buffer as an endless loop. Linear effects run in
    the FFT domain, so reverb tails and filter memory wrap from the end of a loop to
    its start and the seam is continuous by construction.
All functions return new arrays.
"""
import numpy as np
from numba import njit
from scipy import fft as sfft
from scipy.ndimage import map_coordinates, minimum_filter1d, uniform_filter1d

SR = 44100
TAU = 2.0 * np.pi


def db(x):
    return 10.0 ** (x / 20.0)


def mtof(m):
    return 440.0 * 2.0 ** ((np.asarray(m, dtype=float) - 69.0) / 12.0)


def secs(t):
    return max(1, int(round(t * SR)))


def tvec(n):
    return np.arange(n) / SR


# ---------------------------------------------------------------- envelopes
def adsr(n_total, gate, a, d, s, r):
    """Attack / exponential decay / sustain / exponential release. `gate` in seconds."""
    t = tvec(n_total)
    env = np.where(t < a, t / max(a, 1e-5), s + (1 - s) * np.exp(-np.maximum(t - a, 0) / max(d, 1e-4)))
    at_gate = gate / a if gate < a else s + (1 - s) * np.exp(-(gate - a) / max(d, 1e-4))
    rel = at_gate * np.exp(-np.maximum(t - gate, 0) / max(r, 1e-4))
    return np.where(t < gate, env, rel)


def edges(x, fade_in=0.001, fade_out=0.01):
    """Raised-cosine fades so that no buffer starts or stops on a step."""
    y = np.array(x, dtype=float)
    a, b = min(secs(fade_in), len(y) // 2), min(secs(fade_out), len(y) // 2)
    ramp = lambda n: 0.5 - 0.5 * np.cos(np.pi * (np.arange(n) + 0.5) / n)
    shape = (-1,) + (1,) * (y.ndim - 1)
    if a > 0:
        y[:a] *= ramp(a).reshape(shape)
    if b > 0:
        y[-b:] *= ramp(b)[::-1].reshape(shape)
    return y


# ---------------------------------------------------------------- oscillators
@njit(cache=True)
def _blep(t, dt):
    if t < dt:
        t /= dt
        return t + t - t * t - 1.0
    if t > 1.0 - dt:
        t = (t - 1.0) / dt
        return t * t + t + t + 1.0
    return 0.0


@njit(cache=True)
def saw(freq, phase0):
    """Band-limited saw. `freq` is a per-sample array."""
    out = np.empty(len(freq))
    p = phase0 % 1.0
    for i in range(len(freq)):
        dt = min(freq[i] / 44100.0, 0.49)
        out[i] = 2.0 * p - 1.0 - _blep(p, dt)
        p = (p + dt) % 1.0
    return out


@njit(cache=True)
def pulse(freq, width, phase0):
    out = np.empty(len(freq))
    p = phase0 % 1.0
    for i in range(len(freq)):
        dt = min(freq[i] / 44100.0, 0.49)
        v = 1.0 if p < width else -1.0
        out[i] = v + _blep(p, dt) - _blep((p + 1.0 - width) % 1.0, dt) - (2.0 * width - 1.0)
        p = (p + dt) % 1.0
    return out


def sine(freq, phase0=0.0):
    return np.sin(TAU * (np.cumsum(freq) / SR + phase0))


def fm(freq, ratio, index, phase0=0.0, feedback=None):
    """Two-operator phase modulation. `index` is a per-sample array."""
    ph = TAU * np.cumsum(freq) / SR
    mod = np.sin(ph * ratio + TAU * phase0)
    if feedback:
        mod = np.sin(ph * ratio + TAU * phase0 + feedback * mod)
    return np.sin(ph + index * mod)


# ---------------------------------------------------------------- filters (per voice)
@njit(cache=True)
def svf(x, cutoff, q, mode):
    """Zero-delay state variable filter, per-sample cutoff. mode 0 LP, 1 BP, 2 HP."""
    out = np.empty(len(x))
    a = b = 0.0
    k = 1.0 / q
    for i in range(len(x)):
        g = np.tan(np.pi * min(max(cutoff[i], 15.0), 19000.0) / 44100.0)
        a1 = 1.0 / (1.0 + g * (g + k))
        v3 = x[i] - b
        v1 = a1 * a + g * a1 * v3
        v2 = b + g * a1 * a + g * g * a1 * v3
        a, b = 2.0 * v1 - a, 2.0 * v2 - b
        out[i] = v2 if mode == 0 else (v1 if mode == 1 else x[i] - k * v1 - v2)
    return out


def lp(x, fc, q=0.707):
    return svf(np.asarray(x, float), np.full(len(x), float(fc)) if np.isscalar(fc) else fc, q, 0)


def bp(x, fc, q=2.0):
    return svf(np.asarray(x, float), np.full(len(x), float(fc)) if np.isscalar(fc) else fc, q, 1)


def hp(x, fc, q=0.707):
    return svf(np.asarray(x, float), np.full(len(x), float(fc)) if np.isscalar(fc) else fc, q, 2)


@njit(cache=True)
def karplus(noise, period, damp, decay, n):
    """Plucked string with a fractional delay line (linear interp) and one-pole damping."""
    size = int(period) + 4
    buf = np.zeros(size)
    out = np.empty(n)
    last = 0.0
    w = 0
    for i in range(n):
        rd = w - period
        while rd < 0:
            rd += size
        i0 = int(rd)
        fr = rd - i0
        v = buf[i0 % size] * (1 - fr) + buf[(i0 + 1) % size] * fr
        last = v * (1.0 - damp) + last * damp
        exc = noise[i] if i < len(noise) else 0.0
        y = exc + last * decay
        buf[w] = y
        out[i] = y
        w = (w + 1) % size
    return out


# ---------------------------------------------------------------- waveshaping
def tanh_drive(x, drive):
    """Unity small-signal-ish saturation, 2x oversampled to keep aliasing down."""
    if drive <= 0:
        return np.array(x)
    n = len(x)
    up = sfft.irfft(np.concatenate([sfft.rfft(x, axis=0), np.zeros((n // 2 + 1,) + x.shape[1:])]) * 2, 2 * n, axis=0)
    y = np.tanh(up * drive) / np.tanh(drive)
    spec = sfft.rfft(y, axis=0)[: n // 2 + 1] / 2
    return sfft.irfft(spec, n, axis=0)


def crush(x, bits, rate):
    """Bit and sample-rate reduction (zero-order hold), the 'cheap sound card' colour."""
    step = max(1, int(round(SR / rate)))
    idx = (np.arange(len(x)) // step) * step
    q = 2.0 ** (bits - 1)
    return np.round(x[idx] * q) / q


# ---------------------------------------------------------------- circular (loop) processing
def _freqs(n):
    return sfft.rfftfreq(n, 1 / SR)


def _biquad_mag(kind, f, fc, gain_db, q):
    """Complex analog-prototype response evaluated on f (Hz)."""
    s = 1j * f / fc
    a = 10 ** (gain_db / 40)
    if kind == 'lp':
        return 1 / (s * s + s / q + 1)
    if kind == 'hp':
        return s * s / (s * s + s / q + 1)
    if kind == 'peak':
        return (s * s + s * a / q + 1) / (s * s + s / (a * q) + 1)
    if kind == 'low':
        return a * (s * s + np.sqrt(a) / q * s + a) / (a * s * s + np.sqrt(a) / q * s + 1)
    if kind == 'high':
        return a * (a * s * s + np.sqrt(a) / q * s + 1) / (s * s + np.sqrt(a) / q * s + a)
    raise ValueError(kind)


def eq(x, *bands):
    """Circular EQ. bands: (kind, fc, gain_db, q)."""
    n = len(x)
    f = _freqs(n)
    h = np.ones(len(f), complex)
    for kind, fc, gain, q in bands:
        h = h * _biquad_mag(kind, f, fc, gain, q)
    h = h.reshape((-1,) + (1,) * (x.ndim - 1))
    return sfft.irfft(sfft.rfft(x, axis=0, workers=2) * h, n, axis=0, workers=2)


def make_ir(rt_low, rt_high, size=1.0, predelay=0.012, width=1.0, bright=9000, seed=1):
    """Synthetic stereo room: early taps, then noise whose decay shortens with frequency."""
    rng = np.random.default_rng(seed)
    n = secs(max(rt_low, rt_high) * 1.15 + predelay)
    t = tvec(n)
    bands = [(20, 250), (250, 700), (700, 1800), (1800, 4500), (4500, 14000)]
    out = np.zeros((n, 2))
    common = rng.standard_normal(n)
    for i, (lo, hi) in enumerate(bands):
        rt = rt_low + (rt_high - rt_low) * i / (len(bands) - 1)
        for ch in range(2):
            src = common * (1 - width) + rng.standard_normal(n) * width
            spec = np.fft.rfft(src)
            f = np.fft.rfftfreq(n, 1 / SR)
            spec = spec * np.exp(-0.5 * (np.log2(np.maximum(f, 1) / np.sqrt(lo * hi)) / (0.5 * np.log2(hi / lo))) ** 4)
            out[:, ch] += np.fft.irfft(spec, n) * np.exp(-6.908 * t / rt)
    out = out * (1 - np.exp(-t / (0.006 * size)))[:, None]
    late = np.roll(out, secs(predelay), axis=0)
    late[: secs(predelay)] = 0
    for k in range(9):
        at = secs(0.004 + 0.034 * size * rng.random())
        late[at, k % 2] += np.abs(late).max() * 1.6 * rng.uniform(0.3, 1) * (0.86 ** k) * rng.choice([-1, 1])
    late = np.stack([lp(late[:, c], bright) for c in range(2)], axis=1)
    return edges(late / np.sqrt((late ** 2).sum(0)).mean(), 0.0002, 0.05)


def convolve_circular(x, ir):
    """Reverb for a stereo loop; the tail wraps around."""
    n = len(x)
    folded = np.zeros((n, 2))
    for start in range(0, len(ir), n):
        part = ir[start:start + n]
        folded[: len(part)] += part
    spec = sfft.rfft(x, axis=0, workers=2) * sfft.rfft(folded, axis=0, workers=2)
    return sfft.irfft(spec, n, axis=0, workers=2)


def echo(x, time_l, time_r, feedback=0.45, taps=7, damp=3500, low=250):
    """Ping-pong tape echo, circular. Each repeat is darker than the last."""
    out = np.zeros_like(x)
    src = eq(x, ('hp', low, 0, 0.7), ('lp', damp * 1.6, 0, 0.7))
    pos_l = pos_r = 0.0
    for k in range(1, taps + 1):
        src = eq(src, ('lp', damp, 0, 0.6)) * feedback if k > 1 else src
        pos_l, pos_r = k * time_l, k * time_r
        out[:, 0] += np.roll(src[:, k % 2], secs(pos_l))
        out[:, 1] += np.roll(src[:, (k + 1) % 2], secs(pos_r))
    return out


def periodic_lfo(n, hz, phase=0.0):
    """Sine LFO whose period divides the loop exactly."""
    cycles = max(1, round(hz * n / SR))
    return np.sin(TAU * (cycles * np.arange(n) / n + phase))


def tape_wow(x, wow_cents=5.0, flutter_cents=1.5, seed=3, spread=0.0):
    """Slow and fast speed drift. Same seed = same drift, so stems stay in tune."""
    rng = np.random.default_rng(seed)
    n = len(x)
    out = np.empty_like(x)
    for ch in range(x.shape[1]):
        delay = np.zeros(n)
        r2 = np.random.default_rng(seed + (ch * 97 if spread else 0))
        for hz, cents in ((0.31, 0.5 * wow_cents), (0.73, 0.35 * wow_cents), (1.27, 0.25 * wow_cents),
                          (6.3, 0.6 * flutter_cents), (9.7, 0.4 * flutter_cents)):
            depth = (2 ** (cents / 1200) - 1) / (TAU * hz)
            delay += depth * periodic_lfo(n, hz * r2.uniform(0.9, 1.1), r2.random())
        pos = np.arange(n) - (delay * SR)
        out[:, ch] = map_coordinates(x[:, ch], [pos], order=3, mode='grid-wrap')
    del rng
    return out


def chorus(x, depth_ms=2.2, hz=0.6, base_ms=9.0, mix=0.4):
    """Three-voice ensemble per side."""
    n = len(x)
    out = np.array(x) * (1 - mix * 0.4)
    for ch in range(2):
        for v in range(3):
            lfo = periodic_lfo(n, hz * (1 + 0.21 * v), phase=v / 3 + ch * 0.25)
            pos = np.arange(n) - (base_ms + v * 2.3 + depth_ms * lfo) * SR / 1000
            out[:, ch] += mix * 0.5 * map_coordinates(x[:, ch], [pos], order=1, mode='grid-wrap')
    return out


@njit(cache=True)
def _follow(level, att, rel):
    out = np.empty(len(level))
    e = level[0]
    for pas in range(2):  # the second pass starts from the settled state, so it loops
        for i in range(len(level)):
            c = att if level[i] > e else rel
            e = c * e + (1 - c) * level[i]
            out[i] = e
    return out


def follower(x, attack, release):
    mono = np.abs(x).max(axis=1) if x.ndim > 1 else np.abs(x)
    return _follow(mono, np.exp(-1 / (attack * SR)), np.exp(-1 / (release * SR)))


def compress(x, thresh_db, ratio, attack=0.01, release=0.12, knee=6.0, key=None):
    env = follower(x if key is None else key, attack, release)
    over = 20 * np.log10(env + 1e-9) - thresh_db
    over = np.where(over < -knee / 2, 0, np.where(over > knee / 2, over, (over + knee / 2) ** 2 / (2 * knee)))
    gain = db(-over * (1 - 1 / ratio))
    return x * (gain[:, None] if x.ndim > 1 else gain)


def true_peak(x):
    """Inter-sample peak via 4x FFT oversampling, in linear units."""
    n = len(x)
    spec = sfft.rfft(x, axis=0, workers=2)
    pad = np.zeros((2 * n + 1 - len(spec),) + x.shape[1:], complex)
    return float(np.abs(sfft.irfft(np.concatenate([spec, pad]) * 4, 4 * n, axis=0, workers=2)).max())


def limit_gain(x, ceiling, base=None, look=0.004, release=0.06):
    """Gain curve that keeps |base + g*x| <= ceiling. Look-ahead, wraps round the loop."""
    n = len(x)
    spec = lambda s: sfft.irfft(np.concatenate([sfft.rfft(s, axis=0), np.zeros((n // 2 + 1, 2))]) * 2, 2 * n, axis=0)
    up = np.abs(spec(x))
    room = np.maximum(ceiling - (np.abs(spec(base)) if base is not None else 0), 0.02)
    need = np.minimum(1.0, room / np.maximum(up, 1e-9)).min(axis=1)
    need = need[: 2 * n].reshape(-1, 2).min(axis=1)
    w = secs(look) * 2 + 1
    g = minimum_filter1d(need, w, mode='wrap')
    g = 1 - _follow(1 - g, 0.0, np.exp(-1 / (release * SR)))
    g = np.minimum(g, minimum_filter1d(need, w, mode='wrap'))
    return uniform_filter1d(g, secs(look), mode='wrap')


def noise_loop(n, seed, slope_db_oct=0.0, lo=30.0, hi=16000.0):
    """Coloured noise that is itself an exact loop."""
    rng = np.random.default_rng(seed)
    f = _freqs(n)
    mag = np.where((f > lo) & (f < hi), (np.maximum(f, 1) / 1000) ** (slope_db_oct / 6.02), 0)
    y = sfft.irfft(mag * np.exp(1j * TAU * rng.random(len(f))), n)
    return y / (np.sqrt((y ** 2).mean()) + 1e-12)
