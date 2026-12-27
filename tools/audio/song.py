"""Sequencer and mixer.

A Song is an endless loop: notes near the end spill their tails into the start, and every
bus effect is circular, so the rendered buffer has no seam to hide.
Track levels are targets in LUFS, not fader guesses: each track is measured, then set.
"""
from dataclasses import dataclass, field

import numpy as np

import instruments as ins
from dsp import (SR, chorus, compress, convolve_circular, crush, db, echo, eq, follower, make_ir, noise_loop, secs,
                 tanh_drive, tape_wow)
from kit import hit
from master import loudness
from theory import bass_note, parse_chord, parse_line, voice_lead

_ROOMS = {
    # name: rt_low, rt_high, size, predelay, brightness
    'office': (0.7, 0.45, 0.5, 0.006, 7000),
    'yard': (1.5, 0.5, 1.6, 0.03, 5000),
    'cold': (4.2, 2.6, 1.8, 0.03, 9500),
    'alley': (1.7, 0.8, 1.0, 0.018, 5500),
    'web': (2.6, 1.1, 1.2, 0.02, 4500),
    'cathedral': (5.5, 2.0, 2.5, 0.045, 6500),
    'plate': (1.9, 1.5, 0.4, 0.008, 9000),
    'arena': (2.2, 1.1, 1.5, 0.02, 7500),
}


PUNCH_DB = 2.0  # lift for percussion in quiet stems
ATTACK_DB = 4.0  # in fight music, drum peaks stand this far above everything else


@dataclass
class Track:
    name: str
    level: float  # target loudness, LUFS
    stem: str = 'calm'
    pan: float = 0.0
    rev: float = 0.2
    dly: float = 0.0
    duck: float = 0.0  # dB removed under each kick
    push: float = 0.0  # ms, positive = late
    human: float = 5.0  # ms
    low_cut: float = 0.0
    high_cut: float = 0.0
    chorus: float = 0.0
    drive: float = 0.0
    crush: tuple = ()
    eq: tuple = ()
    auto: tuple = ()  # (bar, dB) breakpoints
    punch: bool = False  # percussion skips the tape saturation so that it keeps its attack
    buf: np.ndarray = field(default=None, repr=False)


class Song:
    def __init__(self, name, bpm, bars, beats=4, swing=0.0, grid=0.5, seed=1, room='office', wow=(5.0, 1.5),
                 warmth=1.1, delay_beats=(0.75, 1.0), loop=True, tail=0.0, hiss=-66, fight=False):
        self.name, self.bpm, self.bars, self.beats = name, bpm, bars, beats
        self.swing, self.grid, self.seed, self.room = swing, grid, seed, room
        self.wow, self.warmth, self.delay_beats, self.loop, self.hiss = wow, warmth, delay_beats, loop, hiss
        self.spb, self.fight = 60.0 / bpm, fight
        self.n = int(round((bars * beats * self.spb + tail) * SR))
        self.rng = np.random.default_rng(seed)
        self.tracks, self.score, self.harmony, self.levels = {}, [], [], {}

    # ------------------------------------------------------------ building
    def track(self, name, level, **kw):
        self.tracks[name] = Track(name, level, buf=np.zeros((self.n, 2)), **kw)
        return name

    def changes(self, bar, symbols, bars_each=1.0):
        """Record the harmony; used by the checker and by chord helpers."""
        for i, s in enumerate(symbols.split()):
            self.harmony.append(((bar + i * bars_each) * self.beats, bars_each * self.beats, s))
        return symbols.split()

    def _time(self, beat):
        pair = 2 * self.grid
        k, p = divmod(beat, pair)
        p /= self.grid
        p = p * (1 + self.swing) if p < 1 else (1 + self.swing) + (p - 1) * (1 - self.swing)
        return (k * pair + p * self.grid) * self.spb

    def _put(self, track, y, beat, gain=1.0):
        t = self.tracks[track]
        jitter = np.clip(self.rng.normal(0, t.human), -2.5 * t.human, 2.5 * t.human)
        at = int(round((self._time(beat) + (t.push + jitter) / 1000) * SR))
        if y.ndim == 1:
            ang = (t.pan + 1) * np.pi / 4
            y = y[:, None] * np.array([np.cos(ang), np.sin(ang)]) * 1.2
        elif t.pan:
            y = y * np.array([min(1, 1 - t.pan), min(1, 1 + t.pan)])
        y = y * gain
        if not self.loop:
            at = max(0, at)
            m = min(len(y), self.n - at)
            if m > 0:
                t.buf[at:at + m] += y[:m]
            return
        pos = at % self.n
        while len(y):
            m = min(len(y), self.n - pos)
            t.buf[pos:pos + m] += y[:m]
            y, pos = y[m:], 0

    def note(self, track, inst, beat, midi, dur, vel=0.7, **kw):
        """One note; beat is absolute, dur in beats."""
        v = float(np.clip(vel * self.rng.normal(1, 0.045), 0.08, 1.0))
        voice = getattr(ins, inst) if isinstance(inst, str) else inst
        self._put(track, voice(midi, dur * self.spb, v, self.rng, **kw), beat)
        self.score.append((beat, dur, midi, track, self.tracks[track].stem, v))

    def line(self, track, inst, bar, text, vel=0.7, gate=0.92, up=0, strum=0.0, beat=0.0, **kw):
        """Play a written line starting at a bar."""
        events, length = parse_line(text)
        if abs((beat + length) / self.beats - round((beat + length) / self.beats)) > 1e-6:
            raise ValueError(f'{self.name}/{track} bar {bar}: line is {length} beats, not whole bars')
        for pos, midis, dur, acc in events:
            for k, m in enumerate(midis):
                self.note(track, inst, bar * self.beats + beat + pos + k * strum, m + up, dur * gate, vel * acc, **kw)
        return length

    def comp(self, track, inst, bar, symbols, rhythm, bars_each=1.0, vel=0.6, lo=52, hi=74, voices=4, gate=0.9,
             strum=0.0, **kw):
        """Chords with smooth voice leading. rhythm: [(beat, dur, accent)] per chord."""
        for i, v in enumerate(voice_lead(symbols, lo, hi, voices)):
            base = (bar + i * bars_each) * self.beats
            for pos, dur, acc in rhythm:
                sustained = pos + dur >= 0.9 * bars_each * self.beats and dur >= 1.7
                held = (bars_each * self.beats - pos) * 1.02 if sustained else dur * gate  # no hole before the next chord
                for k, m in enumerate(v):
                    self.note(track, inst, base + pos + k * strum, m, held, vel * acc, **kw)

    def arp(self, track, inst, bar, symbols, order, step=0.25, bars_each=1.0, vel=0.55, lo=60, hi=84, voices=4,
            gate=0.9, **kw):
        """order: string of voice indices, '.' rests, uppercase A-H = index an octave up."""
        for i, v in enumerate(voice_lead(symbols, lo, hi, voices)):
            count = int(round(bars_each * self.beats / step))
            for s in range(count):
                c = order[s % len(order)]
                if c == '.':
                    continue
                m = v[int(c) % len(v)] if c.isdigit() else v[(ord(c) - 65) % len(v)] + 12
                acc = 1.12 if s % 4 == 0 else 0.9
                self.note(track, inst, (bar + i * bars_each) * self.beats + s * step, m, step * gate, vel * acc, **kw)

    def bass(self, track, inst, bar, symbols, pattern, step=0.5, bars_each=1.0, vel=0.75, lo=31, gate=0.9, **kw):
        """Pattern steps: 1 root, 8 octave, 5 fifth, 3 third, 7 seventh, a approach note to the next
        chord, - hold, . rest. Capital letters are not used; 'R' is an accented root."""
        pat = pattern.replace(' ', '').replace('|', '')
        for i, sym in enumerate(symbols):
            root = bass_note(sym, lo)
            nxt = bass_note(symbols[(i + 1) % len(symbols)], lo)
            pc_root, iv, pc_bass = parse_chord(sym)
            tone = lambda want, alt: root + ((pc_root - pc_bass) % 12 + next((x for x in iv if x in want), alt)) % 12
            pitch = {'1': root, 'R': root, '8': root + 12, '5': tone((7, 6, 8), 7), '3': tone((3, 4, 5), 4),
                     '7': tone((10, 11, 9), 7), 'a': nxt - 1 if nxt != root else root + 7}
            count = int(round(bars_each * self.beats / step))
            k = 0
            while k < count:
                c = pat[(i * count + k) % len(pat)]
                hold = 1
                while k + hold < count and pat[(i * count + k + hold) % len(pat)] == '-':
                    hold += 1
                if c in pitch:
                    self.note(track, inst, (bar + i * bars_each) * self.beats + k * step, pitch[c],
                              hold * step * (1.01 if hold == count else gate), vel * (1.2 if c == 'R' else 1.0), **kw)
                k += hold

    def drums(self, track, piece, bar, pattern, bars=1, step=0.25, vel=0.75, every=1, prob=1.0):
        """X accent, x normal, o ghost, . rest, r = 2-stroke roll. The pattern tiles across `bars`."""
        self.tracks[track].punch = True
        amp = {'X': 1.0, 'x': 0.78, 'o': 0.42, 'r': 0.6}
        pat = pattern.replace(' ', '').replace('|', '')
        for i in range(int(round(bars * self.beats / step))):
            c = pat[i % len(pat)]
            if c == '.' or (i // len(pat)) % every or (prob < 1 and self.rng.random() > prob):
                continue
            v = float(np.clip(amp[c] * vel * self.rng.normal(1, 0.06), 0.05, 1))
            for k in range(2 if c == 'r' else 1):
                self._put(track, hit(piece, v * (1 - 0.25 * k), self.rng), bar * self.beats + (i + 0.5 * k) * step)

    def once(self, track, piece, bar, beat=0.0, vel=0.8):
        self.tracks[track].punch = True
        self._put(track, hit(piece, vel, self.rng), bar * self.beats + beat)

    def add_loop_noise(self, track, seed, slope, lo, hi):
        """A bed (fan, hiss, rain of dither) that loops exactly."""
        t = self.tracks[track]
        t.buf += np.stack([noise_loop(self.n, seed + c, slope, lo, hi) for c in range(2)], axis=1) * 0.05

    # ------------------------------------------------------------ mixing
    def _automation(self, t):
        if not t.auto:
            return 1.0
        bars, dbs = zip(*t.auto)
        pos = np.arange(self.n) / SR / self.spb / self.beats
        return db(np.interp(pos, bars, dbs, period=self.bars if self.loop else None))[:, None]

    def _channel(self, t, duck_env):
        x = t.buf
        if t.crush:
            peak = np.abs(x).max() + 1e-9
            x = np.stack([crush(x[:, c] / peak, *t.crush) for c in range(2)], axis=1) * peak
        if t.drive:
            peak = np.abs(x).max() + 1e-9
            x = tanh_drive(x / peak, t.drive) * peak
        bands = list(t.eq)
        if t.low_cut:
            bands.append(('hp', t.low_cut, 0, 0.7))
        if t.high_cut:
            bands.append(('lp', t.high_cut, 0, 0.7))
        if bands:
            x = eq(x, *bands)
        if t.chorus:
            x = chorus(x, mix=t.chorus)
        lufs = loudness(x)
        x = x * db(t.level - lufs) if lufs > -90 else x
        x = x * self._automation(t)
        if t.duck and duck_env is not None:
            x = x * db(-t.duck * duck_env)[:, None]
        return x

    def _duck_env(self):
        kicks = [t.buf for t in self.tracks.values() if t.name.startswith('kick')]
        if not kicks or not np.abs(kicks[0]).max():
            return None
        env = follower(sum(kicks), 0.001, 0.11)
        return np.minimum(env / (np.percentile(env, 99.5) + 1e-9), 1.0)

    def render(self):
        """-> {stem: stereo float buffer} before loudness mastering."""
        room = make_ir(*_ROOMS[self.room][:4], bright=_ROOMS[self.room][4], seed=self.seed)
        duck_env = self._duck_env()
        out = {}
        for stem in dict.fromkeys(t.stem for t in self.tracks.values()):
            dry, wet, dly, hits = (np.zeros((self.n, 2)) for _ in range(4))
            for t in (t for t in self.tracks.values() if t.stem == stem):
                x = self._channel(t, duck_env)
                if t.punch:
                    hits += x
                else:
                    dry += x
                wet += x * t.rev
                dly += x * t.dly
            if np.abs(dly).max() > 0:
                rep = echo(dly, self.delay_beats[0] * self.spb, self.delay_beats[1] * self.spb)
                dry, wet = dry + rep, wet + rep * 0.25
            verb = convolve_circular(eq(wet, ('hp', 190, 0, 0.7), ('peak', 320, -3, 0.8)), room)
            mix = tape_wow(dry + verb, *self.wow, seed=self.seed)
            mix = compress(mix, loudness(mix) + 9, 1.8, 0.02, 0.2)
            peak = np.abs(mix).max() + 1e-9
            mix = tanh_drive(mix / peak, self.warmth) * peak
            peak_of = lambda y: np.percentile(np.abs(y), 99.95) + 1e-9
            loud = self.fight or stem == 'combat'
            hits = hits * (db(ATTACK_DB) * peak_of(mix) / peak_of(hits) if loud else db(PUNCH_DB))
            self.levels[stem] = peak_of(hits) / peak_of(mix)
            mix = mix + hits
            if stem == 'calm' and self.hiss:
                bed = np.stack([noise_loop(self.n, self.seed + 50 + c, -3.0, 200, 17000) for c in range(2)], axis=1)
                mix = mix + bed * db(self.hiss)
            out[stem] = mix
        return out


def tail_fade(x, start, end):
    """Linear-in-dB style fade for non-looping cues."""
    t = np.arange(len(x)) / SR
    g = 0.5 + 0.5 * np.cos(np.pi * np.clip((t - start) / (end - start), 0, 1))
    return (x * g[:, None])[: secs(end)]
