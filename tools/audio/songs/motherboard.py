"""THE MOTHERBOARD. A tidy civil service that runs on a clock.

C major seen from D dorian, 96 bpm, straight-ish 16ths. The harmony walks the circle of
fifths because that is what an orderly machine would do. Relay ticks keep the bus clock.
The startup motif appears in the middle eight, on brass, over F.
"""
from song import Song

A1 = 'Dm9 G13 Cmaj9 Fmaj9 Bm7b5 E7b9 Am9 A7b9'
A2 = 'Dm9 G13 Em7 A7b9 Dm9 Fm6 Cmaj9 C9'
B = 'Fmaj9 Fmaj9 Em7 Am9 Dm9 G13 Em7b5 A7b9'
C = 'Fmaj9 Fm6 Cmaj9 Am9 Dm9 Bbmaj7 E7b9 A7b9'

TUNE_A1 = '''.:.5 A4:.5 D5:.5 E5:.5 F5:1! E5:.5 D5:.5 | E5:1.5 B4:.5 D5:1 .:1 |
 .:.5 G4:.5 C5:.5 D5:.5 E5:1! D5:.5 C5:.5 | A4:2 C5:1 .:1 |
 .:.5 D5:.5 F5:.5 A5:.5 G5:1! F5:.5 D5:.5 | G#4:1 B4:.5 D5:.5 F5:1 E5:1 |
 C5:1.5 B4:.5 E5:2 | C#5:.5 E5:.5 G5:.5 Bb5:.5 A5:1.5 .:.5'''
TUNE_A2 = '''A5:1! F5:.5 D5:.5 E5:1 F5:1 | B4:1.5 D5:.5 E5:2 | G5:1 E5:.5 B4:.5 D5:2 |
 C#5:1 E5:.5 G5:.5 Bb5:1! A5:1 | F5:1.5 E5:.5 D5:1 A4:1 | Ab4:1 C5:1 D5:1 F5:1 |
 E5:3 D5:1 | G4:1 Bb4:1 E5:1.5 .:.5'''
MOTIF_B = '''C4:1! G4:.5 F4:.5 C5:1! A4:3 .:2 | E4:1! B4:.5 A4:.5 E5:1! C5:3 .:2 |
 D4:1! A4:.5 G4:.5 D5:1! B4:3 .:2 | G4:1 Bb4:1 A4:1 G4:1 | C#5:2 A4:1 .:1'''
ANSWER_C = '''.:2 C5:.5 D5:.5 E5:1 | D5:1.5 C5:.5 Ab4:2 | .:1 G4:1 E5:1 D5:1 | C5:2 B4:1 G4:1 |
 A4:1.5 C5:.5 F5:1 E5:1 | D5:2 F5:1 A5:1 | G#5:1 F5:.5 E5:.5 D5:1 B4:1 | C#5:1 E5:1 G5:1 .:1'''


def _calm(s, a1, a2, b, c):
    s.track('ep', -24, rev=0.22, chorus=0.25, auto=((0, 0), (15, 0), (16, -2), (24, -1), (31, 0)))
    s.track('clock', -29, pan=0.35, rev=0.3, dly=0.12)
    s.track('bass_soft', -25, rev=0.04, high_cut=1400)
    s.track('reed', -23, pan=-0.12, rev=0.3, dly=0.15)
    s.track('horn', -24, rev=0.35, dly=0.12, human=8)
    s.track('ticks', -34, pan=-0.3, rev=0.18, human=2)
    s.track('desk', -37, pan=0.5, rev=0.3)
    off = [(0, 1.4, 1.0), (2.5, 1.0, 0.75)]
    push = [(0.5, 0.75, 0.8), (1.5, 1.3, 1.0), (3.5, 0.45, 0.7)]
    s.comp('ep', 'ep', 0, a1, off, vel=0.5, voices=4)
    s.comp('ep', 'ep', 8, a2, push, vel=0.52, voices=4)
    s.comp('ep', 'ep', 16, b, [(0, 3.6, 1.0)], vel=0.5, voices=4, strum=0.02)
    s.comp('ep', 'ep', 24, c, off, vel=0.45, voices=4)
    s.arp('clock', 'marimba', 0, a1 + a2, '0.2.1.3.0.2.3.1.', vel=0.5, lo=62, hi=81)
    s.arp('clock', 'marimba', 16, b, '02130213', vel=0.42, lo=64, hi=83)
    s.arp('clock', 'marimba', 28, c[4:], '0...2...1...3...', vel=0.45, lo=62, hi=81)
    s.bass('bass_soft', 'round_bass', 0, a1, '1--5 8-5-', lo=33, vel=0.6)
    s.bass('bass_soft', 'round_bass', 8, a2, '1--5 1-3a', lo=33, vel=0.62)
    s.bass('bass_soft', 'round_bass', 16, b, '1---5---', lo=33, vel=0.55)
    s.bass('bass_soft', 'round_bass', 24, c, '1-----5a', lo=33, vel=0.55)
    s.line('reed', 'reed', 0, TUNE_A1, vel=0.62)
    s.line('reed', 'reed', 8, TUNE_A2, vel=0.66)
    s.line('horn', 'fm_brass', 16, MOTIF_B, vel=0.5, up=12, bite=0.7)
    s.line('reed', 'reed', 24, ANSWER_C, vel=0.5)
    s.drums('ticks', 'tick_relay', 0, 'x...o...x...o.o.', bars=32, vel=0.6)
    s.drums('desk', 'typewriter', 0, '....x.xx........' + '..........x.x.xx', bars=16, vel=0.5, prob=0.8)
    for bar in (7, 15, 23):
        s.once('desk', 'carriage', bar, 3.0, 0.6)


def _combat(s, a1, a2, b, c):
    s.track('kick', -23, stem='combat', rev=0.03, human=1.5)
    s.track('snare', -24.5, stem='combat', rev=0.16, human=3, push=4)
    s.track('hats', -31, stem='combat', pan=0.25, rev=0.06, human=2.5)
    s.track('metal', -32, stem='combat', pan=-0.4, rev=0.3)
    s.track('drive', -22.5, stem='combat', duck=5, rev=0.02, drive=0.8, human=2)
    s.track('stabs', -26.5, stem='combat', duck=2, rev=0.25, dly=0.1)
    s.track('pulse', -29, stem='combat', pan=-0.3, duck=3, rev=0.15, dly=0.2, high_cut=7000)
    for bar, bars, kick, snare in ((0, 8, 'X...x..o..x.....', '....X.......X..o'),
                                   (8, 8, 'X..x..x...x..o..', '....X..o....X.o.'),
                                   (16, 8, 'X.......X.....x.', '....X.......X...'),
                                   (24, 4, 'X.......X.......', '............X...'),
                                   (28, 4, 'X...X...X...X.X.', '....X..o....X.oo')):
        s.drums('kick', 'kick_round', bar, kick, bars=bars, vel=0.9)
        s.drums('snare', 'snare_relay', bar, snare, bars=bars, vel=0.85)
    s.drums('hats', 'hat_key', 0, 'xoxoXoxo', bars=24, vel=0.7)
    s.drums('hats', 'hat_noise', 8, '..x...x...x...xx', bars=16, vel=0.6)
    s.drums('hats', 'hat_key', 24, 'x.o.X.o.', bars=8, vel=0.7)
    for bar in (0, 8, 16):
        s.once('metal', 'crash_glass', bar, 0, 0.6)
    s.drums('metal', 'clank', 0, '...............x' + '......x.........', bars=16, vel=0.55)
    s.drums('snare', 'tom', 7, '........x.x.xxX.', bars=1, vel=0.7)
    s.drums('snare', 'tom', 23, '....x...x.x.xxX.', bars=1, vel=0.7)
    s.bass('drive', 'fm_bass', 0, a1, '1.1.8.1.1.5.8.a.', step=0.25, lo=31, vel=0.75, gate=0.8)
    s.bass('drive', 'fm_bass', 8, a2, '1.18.1.51.1.8.aa', step=0.25, lo=31, vel=0.78, gate=0.8)
    s.bass('drive', 'fm_bass', 16, b, 'R-..1.1.8-..5.1.', step=0.25, lo=31, vel=0.75, gate=0.85)
    s.bass('drive', 'fm_bass', 24, c, '1---..1.8---..5.', step=0.25, lo=31, vel=0.7, gate=0.9)
    hits = [(0.75, 0.3, 0.9), (1.5, 0.3, 1.0), (3.25, 0.4, 0.8)]
    s.comp('stabs', 'fm_brass', 0, a1, hits, vel=0.55, lo=55, hi=72, voices=3)
    s.comp('stabs', 'fm_brass', 8, a2, [(0, 0.3, 1.0), (1.75, 0.3, 0.8), (2.5, 0.6, 1.0)], vel=0.58, lo=55, hi=72, voices=3)
    s.comp('stabs', 'bowed', 16, b, [(0, 3.9, 1.0)], vel=0.6, lo=55, hi=76, voices=4)
    s.comp('stabs', 'bowed', 24, c, [(0, 3.9, 0.8)], vel=0.55, lo=55, hi=76, voices=4)
    s.arp('pulse', 'chip', 8, a2 + b, '0123A321', vel=0.5, lo=60, hi=79, gate=0.7)


def build():
    s = Song('motherboard', 96, 32, swing=0.1, grid=0.25, seed=11, room='office', wow=(4, 1.2), delay_beats=(0.75, 1.5))
    parts = (s.changes(0, A1), s.changes(8, A2), s.changes(16, B), s.changes(24, C))
    _calm(s, *parts)
    _combat(s, *parts)
    return s
