"""Unit tests for the audio toolchain.

    cd tools/audio && ../../.tools/venv-audio/bin/python -m unittest test_audio_tools
"""
import unittest

import numpy as np

import instruments
from dsp import SR, convolve_circular, db, echo, limit_gain, make_ir, mtof, tape_wow, true_peak
from song import Song
from theory import CHORDS, chord_pcs, note, parse_line, voice_lead


def tone_loop(n=SR * 2, cycles=440):
    y = 0.5 * np.sin(2 * np.pi * cycles * np.arange(n) / n)
    return np.stack([y, y], axis=1)


class Theory(unittest.TestCase):
    def test_note_names(self):
        self.assertEqual([note('A4'), note('C#4'), note('Bb3')], [69, 61, 58])

    def test_line_lengths_and_accents(self):
        events, length = parse_line('C4:1! .:.5 E4,G4:.5? | A4:2')
        self.assertEqual(length, 4)
        self.assertEqual(events[1][1], [64, 67])
        self.assertGreater(events[0][3], events[1][3])

    def test_every_chord_quality_voices_inside_its_range(self):
        for quality in CHORDS:
            for v in voice_lead([f'C{quality}', f'F#{quality}'], 52, 74):
                self.assertTrue(all(52 <= m <= 74 for m in v), quality)

    def test_voicing_uses_only_chord_tones(self):
        for sym in ('Dm9', 'G13', 'Bbmaj7#11', 'E7b9'):
            self.assertTrue({m % 12 for m in voice_lead([sym])[0]} <= chord_pcs(sym))


class Circular(unittest.TestCase):
    def assert_loops(self, y):
        joined = np.concatenate([y[-50:], y[:50]])[:, 0]
        self.assertLess(np.abs(np.diff(joined, 2)).max(), 1.3 * np.abs(np.diff(y[:, 0], 2)).max())

    def test_reverb_echo_and_wow_keep_the_seam(self):
        x = tone_loop()
        self.assert_loops(convolve_circular(x, make_ir(1.0, 0.5)))
        self.assert_loops(echo(x, 0.31, 0.47))
        self.assert_loops(tape_wow(x, 15, 3))

    def test_limiter_holds_the_sum_under_the_ceiling(self):
        base, extra = tone_loop() * 0.8, tone_loop(cycles=330) * 2
        out = base + extra * limit_gain(extra, db(-1.5), base)[:, None]
        self.assertLess(true_peak(out), db(-1.0))


class Voices(unittest.TestCase):
    def test_voices_are_in_tune_finite_and_end_quietly(self):
        rng = np.random.default_rng(0)
        for name in ('ep', 'reed', 'pluck', 'fm_brass', 'organ', 'music_box', 'vibes', 'lead_saw'):
            y = getattr(instruments, name)(69, 1.0, 0.7, rng)
            mono = y if y.ndim == 1 else y.mean(axis=1)
            self.assertTrue(np.isfinite(mono).all(), name)
            self.assertLess(np.abs(mono[-8:]).max(), 0.01, name)
            spec = np.abs(np.fft.rfft(mono[:SR] * np.hanning(SR), SR * 8))
            band = slice(int(420 * 8), int(460 * 8))
            peak = (np.argmax(spec[band]) + band.start) / 8
            self.assertLess(abs(1200 * np.log2(peak / mtof(69))), 20, name)


class Sequencer(unittest.TestCase):
    def test_note_at_the_end_wraps_to_the_start(self):
        s = Song('t', 120, 1, hiss=0)
        s.track('a', -20, human=0)
        s.note('a', 'vibes', 3.5, 69, 1)
        self.assertGreater(np.abs(s.tracks['a'].buf[: SR // 10]).max(), 0.01)

    def test_a_line_that_does_not_fill_its_bars_is_rejected(self):
        s = Song('t', 120, 2)
        s.track('a', -20)
        with self.assertRaises(ValueError):
            s.line('a', 'ep', 0, 'C4:1 D4:1 E4:1')


if __name__ == '__main__':
    unittest.main()
