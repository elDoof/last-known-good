"""THE BLACK MARKET. Something is being sold and nobody will say what.

E phrygian dominant, 104 bpm, 3-3-2 underneath everything. Lute through a cheap converter,
dub bass, organ skanks with tape echo, coins instead of a shaker. The keygen arpeggio
turns up in the fight stem. The motif is bent into the minor and handed to the lute.
"""
from song import Song

A = 'E7b9 E7b9 Fmaj7 E7b9 Am9 Dm6 E7b9 E7b9'
B = 'Dm9 Dm9 Fmaj7 E7b9 Am9 C7 B7b9 E7b9'
C = 'Am9 Am9 Fmaj7 Fmaj7 Dm6 Dm6 E7b9 E7b9'

LUTE_A = '''E5:.75! F5:.75 E5:.5 D5:.5 C5:.5 B4:1 | G#4:.75! A4:.75 B4:.5 E4:1.5 .:.5 |
 A4:.75! C5:.75 E5:.5 F5:1 E5:.5 C5:.5 | B4:.75 C5:.75 B4:.5 G#4:1.5 .:.5 |
 A4:.75! B4:.75 C5:.5 E5:1.5 .:.5 | F5:.75! E5:.75 D5:.5 B4:1.5 .:.5 |
 .:.5 G#4:.5 B4:.5 D5:.5 F5:.5! E5:.5 D5:.5 B4:.5 | E5:2.5 .:1.5'''
MOTIF_B = '''A4:1! E5:.5 D5:.5 A5:1! F5:3 E5:1 D5:1 | C5:1! E5:.5 A5:.5 C6:1! B5:.5 A5:.5 | G#5:2 B5:1 E5:1 |
 A5:1! E5:.5 C5:.5 B4:1 C5:1 | Bb4:.75 C5:.75 E5:.5 G5:1.5 .:.5 | F#5:.75! A5:.75 C6:.5 B5:1 D#5:1 | E5:1 F5:.5 E5:.5 D5:.5 B4:.5 G#4:1'''
WHISPER_C = '''.:2 E5:.75? C5:.75? B4:.5? | A4:2 .:2 | .:2 F5:.75? E5:.75? C5:.5? | A4:2 .:2 |
 .:2 D5:.75? B4:.75? A4:.5? | F4:2 .:2 | .:.5 G#4:.25 B4:.25 D5:.25 F5:.25 E5:.5 D5:.5 B4:.5 G#4:.5 F4:.5 | E4:2 .:2'''


def _calm(s, a1, b, c, a2):
    s.track('dub', -23, rev=0.05, high_cut=1800)
    s.track('lute', -22.5, pan=-0.15, rev=0.25, dly=0.25)
    s.track('skank', -28, pan=0.3, rev=0.2, dly=0.5, low_cut=300)
    s.track('haze', -29, rev=0.3, low_cut=140, high_cut=2600)
    s.track('coins', -34, pan=-0.4, rev=0.2, human=6)
    s.track('door', -33, pan=0.55, rev=0.6, dly=0.3)
    full = a1 + b + c + a2
    s.bass('dub', 'round_bass', 0, a1, '1--1--5-|1--..8a-', step=0.5, bars_each=1, lo=33, vel=0.68)
    s.bass('dub', 'round_bass', 8, b, '1--1--5a', lo=33, vel=0.68)
    s.bass('dub', 'sub_bass', 16, c, '1-----..', lo=33, vel=0.7)
    s.bass('dub', 'round_bass', 24, a2, '1--1--5a', lo=33, vel=0.7)
    s.line('lute', 'lute', 0, LUTE_A, vel=0.7)
    s.line('lute', 'lute', 8, MOTIF_B, vel=0.74)
    s.line('lute', 'lute', 16, WHISPER_C, vel=0.6)
    s.line('lute', 'lute', 24, LUTE_A, vel=0.72)
    s.line('haze', 'theremin', 24, '''B4:4 | D5:4 | C5:4 | B4:4 | C5:4 | D5:2 F5:2 | D5:4 | B4:4''', vel=0.5)
    s.comp('skank', 'organ', 0, a1 + b, [(1, 0.22, 1.0), (3, 0.22, 0.9)], vel=0.55, lo=59, hi=76, voices=3)
    s.comp('skank', 'organ', 16, c, [(1, 0.22, 1.0)], vel=0.55, lo=59, hi=76, voices=3)
    s.comp('skank', 'organ', 24, a2, [(1, 0.22, 1.0), (2.5, 0.2, 0.6), (3, 0.22, 0.9)], vel=0.55, lo=59, hi=76, voices=3)
    s.comp('haze', 'pad', 8, b + c, [(0, 3.9, 1.0)], vel=0.5, lo=50, hi=66, voices=3)
    s.drums('coins', 'chain', 0, 'x..x..x.', step=0.5, bars=32, vel=0.5)
    s.drums('coins', 'shaker_dice', 0, '.xo.xo.x', step=0.5, bars=32, vel=0.5)
    s.drums('door', 'barrel', 0, '.' * 28 + 'x...', step=0.5, bars=32, vel=0.6)
    return full


def _combat(s, a1, b, c, a2):
    s.track('kick', -23, stem='combat', rev=0.04, human=2)
    s.track('clap', -26, stem='combat', rev=0.2, human=3, push=5)
    s.track('hand', -26.5, stem='combat', pan=-0.3, rev=0.18, human=5)
    s.track('hats', -32.5, stem='combat', pan=0.3, rev=0.06)
    s.track('growl', -22, stem='combat', duck=5, rev=0.03, drive=1.0, human=2)
    s.track('keygen', -28.5, stem='combat', pan=0.35, duck=3, rev=0.15, dly=0.22, high_cut=7500)
    s.track('muscle', -26, stem='combat', pan=-0.1, duck=2, rev=0.22)
    groove = ((0, 8, 'X.....x...X.....', '....X.......X...'), (8, 8, 'X..x..x...X..x..', '....X.......X..o'),
              (16, 8, 'X.......X.......', '........X.......'), (24, 8, 'X..x..X...x.X...', '....X..o....X.oo'))
    for bar, bars, kick, clap in groove:
        s.drums('kick', 'kick_round', bar, kick, bars=bars, vel=0.92)
        s.drums('clap', 'clap_cards', bar, clap, bars=bars, vel=0.85)
    s.drums('hand', 'tom_hi', 0, 'x..x..x.o.x...o.', bars=16, vel=0.65)
    s.drums('hand', 'rim_key', 0, '..o..o.x..o.xo.x', bars=16, vel=0.7)
    s.drums('hand', 'tom_hi', 24, 'x..x..x.o.xx..oo', bars=8, vel=0.72)
    s.drums('hand', 'tom', 23, '....x.x.x.xxXxXX', bars=1, vel=0.85)
    s.drums('hats', 'hat_noise', 0, 'xoxxoxxoxoxxoxxo', bars=16, vel=0.55)
    s.drums('hats', 'hat_key', 16, 'x..x..x.x..x..x.', bars=8, vel=0.7)
    s.drums('hats', 'hat_noise', 24, 'xoXxoXxoxoXxoXxo', bars=8, vel=0.6)
    s.bass('growl', 'acid_bass', 0, a1, '1..1..8.1..15.a.', step=0.25, lo=28, vel=0.72, cut=800, q=2.2)
    s.bass('growl', 'acid_bass', 8, b, '1..1.18.1..15.8a', step=0.25, lo=28, vel=0.76, cut=1000, q=2.4)
    s.bass('growl', 'acid_bass', 16, c, '1-------1-----a-', step=0.25, lo=28, vel=0.66, cut=450, q=1.6)
    s.bass('growl', 'acid_bass', 24, a2, '1..1.18.1.8157a.', step=0.25, lo=28, vel=0.8, cut=1200, q=2.6)
    s.arp('keygen', 'chip', 8, b, '012A012A', vel=0.55, lo=64, hi=82, gate=0.8)
    s.arp('keygen', 'chip', 24, a2, '0A1B2A1B', vel=0.55, lo=64, hi=82, gate=0.8)
    stab = [(0, 0.3, 1.0), (0.75, 0.3, 0.8), (1.5, 0.4, 1.0)]
    s.comp('muscle', 'fm_brass', 0, a1, stab, vel=0.6, lo=47, hi=64, voices=3)
    s.comp('muscle', 'bowed', 8, b, [(0, 3.8, 1.0)], vel=0.65, lo=50, hi=67, voices=3)
    s.comp('muscle', 'bowed', 16, c, [(0, 3.8, 0.8)], vel=0.6, lo=50, hi=67, voices=3)
    s.comp('muscle', 'fm_brass', 24, a2, stab + [(3, 0.4, 0.9)], vel=0.64, lo=47, hi=64, voices=3)


def build():
    s = Song('blackmarket', 104, 32, swing=0.08, grid=0.25, seed=41, room='alley', wow=(6, 2), warmth=1.4, delay_beats=(0.75, 1.5))
    parts = (s.changes(0, A), s.changes(8, B), s.changes(16, C), s.changes(24, A))
    _calm(s, *parts)
    _combat(s, *parts)
    return s
