"""THE JUNKYARD. A minor blues for things that were thrown away.

84 bpm with a full triplet shuffle. Two twelve-bar choruses and an eight-bar bridge.
Neglected piano, resonator slide, a tuba, and percussion found on the ground.
The motif is in the bridge, on the slide, over F and C.
"""
from song import Song

BLUES = 'Am7 Dm9 Am7 Am7 Dm9 Dm9 Am7 Am7/G F7 E7#9 Am7 E7#9'
BRIDGE = 'Fmaj7 C/E Dm7 Am7 Bb7 Bb7 E7b9 E7#9'

SLIDE_1 = '''.:1 E4:.5 G4:.5 A4:1.5! G4:.5 | F4:1 D4:2.5 .:.5 | .:1 A4:.5 C5:.5 D5:.5! Eb5:.5 D5:.5 C5:.5 | A4:3 .:1 |
 .:1 D5:.5 F5:.5 E5:1! D5:1 | C5:1 A4:1 F4:1.5 .:.5 | E4:1 G4:.5 A4:.5 C5:1! A4:1 | G4:2 E4:1.5 .:.5 |
 A4:1 C5:.5 Eb5:.5! C5:1 A4:1 | G#4:1 B4:1 G4:1 E4:1 | A4:3 .:1 | .:4'''
PIANO_2 = '''A5:.5 C6:.5 A5:.5 G5:.5 E5:1! .:1 | .:1 F5:.5 A5:.5 C6:.5! A5:.5 F5:1 |
 E5,A5:1! .:.5 C6:.5 D6:.5 Eb6:.5 D6:.5 C6:.5 | A5:1 G5:.5 E5:.5 G5:1 .:1 |
 D5,F5:1! .:.5 A5:.5 C6:1 A5:1 | F5:.5 E5:.5 D5:1 .:2 | .:1 E5:.5 G5:.5 A5:.5! C6:.5 E6:1 | D6:.5 C6:.5 A5:1 G5:1 .:1 |
 Eb5,A5:1! C6:.5 A5:.5 Eb5:1 C5:1 | D5:.5 G#5:.5 B5:.5 D6:.5 G5:1 E5:1 | A5:.5 E5:.5 C5:.5 E5:.5 A4:1 .:1 |
 .:1 E5:.5 G5:.5 G#5:1! B5:1'''
MOTIF_BRIDGE = '''C4:1! G4:.5 F4:.5 C5:1! A4:3 .:2 | D4:1! A4:.5 G4:.5 D5:1! C5:2.5 A4:1 .:1.5 |
 .:1 D5:.5 F5:.5 Ab5:1! F5:1 | D5:2 Bb4:1 .:1 | B4:1 D5:.5 F5:.5 E5:1! D5:1 | G#4:1 B4:1 E4:1.5 .:.5'''


def _calm(s, blues, bridge):
    s.track('tuba', -24.5, rev=0.12, low_cut=40)
    s.track('piano', -24, pan=0.2, rev=0.22, high_cut=7500)
    s.track('right_hand', -24, pan=0.28, rev=0.3, dly=0.08, high_cut=8000)
    s.track('slide', -22, pan=-0.22, rev=0.32, dly=0.18)
    s.track('chain', -35, pan=0.45, rev=0.35)
    s.track('brush', -35, pan=-0.35, rev=0.2, push=6)
    s.bass('tuba', 'tuba', 0, blues, '1-..5-..', lo=31, vel=0.62)
    s.bass('tuba', 'tuba', 12, blues, '1-..5-.a', lo=31, vel=0.65)
    s.bass('tuba', 'tuba', 24, bridge, '1---5---', lo=31, vel=0.6)
    back = [(1, 0.45, 1.0), (3, 0.45, 0.9)]
    late = [(1, 0.4, 1.0), (2.5, 0.3, 0.6), (3, 0.5, 0.95)]
    s.comp('piano', 'tack_piano', 0, blues, back, vel=0.5, lo=52, hi=70, voices=3, strum=0.012)
    s.comp('piano', 'tack_piano', 12, blues, late, vel=0.52, lo=52, hi=70, voices=3, strum=0.012)
    s.comp('piano', 'tack_piano', 24, bridge, [(0, 1.8, 1.0), (2, 1.6, 0.75)], vel=0.5, lo=52, hi=72, voices=4, strum=0.03)
    s.line('slide', 'slide_guitar', 0, SLIDE_1, vel=0.7)
    s.line('right_hand', 'tack_piano', 12, PIANO_2, vel=0.62)
    s.line('slide', 'slide_guitar', 24, MOTIF_BRIDGE, vel=0.72, start=-3.0)
    s.drums('chain', 'chain', 0, '..x...x.', bars=32, step=0.5, vel=0.55)
    s.drums('brush', 'brush', 0, 'xoxoxoxo', bars=32, step=0.5, vel=0.6)


def _combat(s, blues, bridge):
    s.track('kick', -23, stem='combat', rev=0.08, human=4)
    s.track('snare', -25, stem='combat', rev=0.2, human=5, push=8)
    s.track('scrap', -27, stem='combat', pan=-0.35, rev=0.28, human=6)
    s.track('shaker', -32, stem='combat', pan=0.4, rev=0.1, human=4)
    s.track('walk', -22, stem='combat', duck=3.5, rev=0.04, drive=1.2)
    s.track('banjo', -26.5, stem='combat', pan=0.42, rev=0.15, duck=1.5)
    s.track('horns', -26, stem='combat', pan=-0.15, rev=0.3, dly=0.08)
    for bar, bars, kick, snare in ((0, 12, 'X...x.x.', '..X...X.'), (12, 12, 'X..xx..x', '..X..oX.'), (24, 8, 'X.......', '....X...')):
        s.drums('kick', 'kick_stomp', bar, kick, bars=bars, step=0.5, vel=0.9)
        s.drums('snare', 'snare_sheet', bar, snare, bars=bars, step=0.5, vel=0.85)
    s.drums('scrap', 'clank', 0, '.x.o.x.o.x.o.xox', bars=24, step=0.5, vel=0.7)
    s.drums('scrap', 'barrel', 0, '.......x........', bars=24, step=0.5, vel=0.8)
    s.drums('scrap', 'anvil', 24, 'x.......', bars=8, step=0.5, vel=0.7)
    s.drums('shaker', 'shaker_dice', 0, 'xoXoxoXo', bars=32, step=0.5, vel=0.7)
    s.drums('scrap', 'tom', 11, '....xxXx', bars=1, step=0.5, vel=0.85)
    s.drums('scrap', 'tom', 23, 'x.xxxxXX', bars=1, step=0.5, vel=0.85)
    s.once('scrap', 'crash_junk', 12, 0, 0.8)
    s.once('scrap', 'crash_junk', 24, 0, 0.8)
    s.bass('walk', 'round_bass', 0, blues, '1-3-5-a-', lo=28, vel=0.8)
    s.bass('walk', 'round_bass', 12, blues, '1-1357a-', lo=28, vel=0.82)
    s.bass('walk', 'round_bass', 24, bridge, '1-..1-5a', lo=28, vel=0.8)
    s.arp('banjo', 'pluck', 0, blues + blues, '02130213', step=0.5, vel=0.6, lo=57, hi=76, damp=0.12, pos=0.08, decay=0.99)
    s.comp('banjo', 'pluck', 24, bridge, [(0, 1.5, 1.0), (2, 1.5, 0.8)], vel=0.6, lo=57, hi=76, strum=0.06)
    s.comp('horns', 'fm_brass', 12, blues, [(0, 0.35, 1.0), (1.5, 0.3, 0.8)], vel=0.6, lo=55, hi=70, voices=3)
    s.comp('horns', 'fm_brass', 24, bridge, [(0, 3.4, 0.9)], vel=0.5, lo=53, hi=70, voices=3)
    s.line('horns', 'fm_brass', 2, '.:2 A3,A4:.5! C4,C5:.5 D4,D5:1 | .:4', vel=0.7)
    s.line('horns', 'fm_brass', 6, '.:2 A3,A4:.5! G3,G4:.5 E3,E4:1 | .:4', vel=0.7)


def build():
    s = Song('junkyard', 84, 32, swing=0.31, grid=0.5, seed=23, room='yard', wow=(9, 2.5), warmth=1.5, delay_beats=(1.0, 1.5))
    blues = s.changes(0, BLUES)
    s.changes(12, BLUES)
    bridge = s.changes(24, BRIDGE)
    _calm(s, blues, bridge)
    _combat(s, blues, bridge)
    return s
