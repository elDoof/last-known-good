"""THE MAINFRAME. A cathedral with one parishioner, who is the building.

C minor, 5/4 at 100 bpm (3+2). Pipe organ, tape choir, a pedal note that never stops, tape
transports. The fight adds a toccata, an anvil and a bass that counts 3-3-2-2.
The motif is in the minor here, in the organ pedals' octave, very slowly certain of itself.
"""
from song import Song

A = 'Cm Abmaj7 Fm9 Gsus4 Cm/Eb Abmaj7 Dm7b5 G7b9'
B = 'Fm9 Cm/Eb Dbmaj7 Abmaj7 Fm9 Dm7b5 G7sus4 G7'
C = 'Cm Bb/C Abmaj7/C Fm/C Cm Dbmaj7/C Ab/C G7b9'
D = 'Fm9 Dbmaj7#11 G7sus4 G7b9'

HYMN_A = '''C5:3 G4:2 | C5:3 Eb5:2 | F5:2 G5:1 Ab5:2 | G5:3 D5:2 | Eb5:3 G5:2 | Ab5:2 G5:1 Eb5:2 | F5:3 D5:2 | B4:3 .:2'''
MOTIF_B = '''C4:1! G4:.5 F4:.5 C5:1! Ab4:2 | G4:3 Eb4:2 | Db4:1! Ab4:.5 Gb4:.5 Db5:1! Bb4:2 | C5:3 Eb5:2 |
 C5:1! G5:.5 F5:.5 C6:1! Ab5:2 | F5:2 Ab5:1 D5:2 | C5:3 F5:2 | D5:2 B4:1 G4:1.5 .:.5'''
LAMPS_C = '''.:3 G5:1? Eb5:1? | .:3 F5:1? D5:1? | .:3 Eb5:1? C5:1? | .:3 Ab5:1? F5:1? | .:3 G5:1? C6:1? | .:3 F5:1? Ab5:1? | .:3 Eb5:1? C5:1? | .:2 B4:1? D5:1? F5:1?'''
LINE_D = '''C5:2 Ab5:3 | G5:2 F5:3 | F5:3 D5:2 | B4:3 D5:2'''


def _calm(s, a, b, c, d):
    s.track('organ', -24, rev=0.42, low_cut=90)
    s.track('hymn', -23, rev=0.45)
    s.track('ooh', -26.5, rev=0.5, low_cut=150)
    s.track('pedal', -25, rev=0.1)
    s.track('lamps', -27, pan=0.3, rev=0.5, dly=0.3)
    s.track('tape', -35, pan=-0.45, rev=0.35)
    s.track('air', -44, rev=0.0)
    s.comp('organ', 'pipe_organ', 0, a, [(0, 4.9, 1.0)], vel=0.5, lo=48, hi=69)
    s.comp('organ', 'pipe_organ', 8, b, [(0, 2.9, 1.0), (3, 1.9, 0.85)], vel=0.52, lo=48, hi=69)
    s.comp('organ', 'pipe_organ', 24, d, [(0, 4.9, 1.0)], vel=0.55, lo=48, hi=69)
    s.line('hymn', 'choir', 0, HYMN_A, vel=0.6, vowel='aah')
    s.line('hymn', 'pipe_organ', 8, MOTIF_B, vel=0.7)
    s.line('hymn', 'fm_brass', 8, MOTIF_B, vel=0.4, bite=0.5)
    s.line('hymn', 'choir', 24, LINE_D, vel=0.65, vowel='aah')
    s.comp('ooh', 'choir', 8, b + c + d, [(0, 4.8, 1.0)], vel=0.55, lo=53, hi=70, voices=3, vowel='ooh', attack=0.7)
    s.bass('pedal', 'sub_bass', 0, a + b + c + d, '1----', step=1, lo=36, vel=0.6)
    s.line('lamps', 'dx_glass', 16, LAMPS_C, vel=0.62)
    s.arp('lamps', 'music_box', 0, a, '0....2..1.', step=0.5, vel=0.4, lo=72, hi=89)
    s.drums('tape', 'floppy', 0, '......x...' + '.' * 10, step=0.5, bars=28, vel=0.7)
    s.drums('tape', 'typewriter', 0, 'o...o...o.x.x.x.o...', bars=28, vel=0.5, prob=0.85)
    s.add_loop_noise('air', 3, -4.0, 60, 1500)


def _combat(s, a, b, c, d):
    s.track('kick', -23, stem='combat', rev=0.08, human=1.5)
    s.track('snare', -24.5, stem='combat', rev=0.24, human=2)
    s.track('metal', -29, stem='combat', pan=-0.3, rev=0.4)
    s.track('hats', -32, stem='combat', pan=0.3, rev=0.08, human=2)
    s.track('count', -22, stem='combat', duck=5, rev=0.03, drive=1.2, human=1.5)
    s.track('toccata', -26.5, stem='combat', pan=0.15, duck=2, rev=0.28)
    s.track('verdict', -25.5, stem='combat', duck=2, rev=0.35)
    parts = ((0, 8, 'X.....x.....X...x...', '........X.........X.'), (8, 8, 'X.....X...x.X.....x.', '....X.....X.....X..o'),
             (16, 6, 'X...........X.......', '................X...'), (22, 6, 'X...X...X...X...X.X.', '....X...X.....X..xXx'))
    for bar, bars, kick, snare in parts:
        s.drums('kick', 'kick_hard', bar, kick, bars=bars, vel=0.92)
        s.drums('snare', 'snare_fat', bar, snare, bars=bars, vel=0.82)
    s.drums('metal', 'anvil', 0, 'x...................', bars=28, vel=0.75, every=2)
    s.drums('metal', 'typewriter', 8, 'x.xxx.xxx.xxx.xxx.xx', bars=8, vel=0.7)
    for bar in (0, 8, 16, 24):
        s.once('metal', 'gong', bar, 0, 0.9)
    s.drums('hats', 'hat_noise', 0, 'x.o.x.o.x.o.x.o.x.oo', bars=16, vel=0.6)
    s.drums('hats', 'hat_noise', 22, 'xoxoxoxoxoxoxoxoxoxx', bars=6, vel=0.6)
    s.drums('snare', 'tom', 15, '......x.x.xxx.x.XxXX', bars=1, vel=0.85)
    s.bass('count', 'fm_bass', 0, a, 'R.11.1R.1.R.8.5.1.a.', step=0.25, lo=31, vel=0.76, gate=0.8, growl=1.2)
    s.bass('count', 'fm_bass', 8, b, 'R.18.1R.18R.8.R.5.a.', step=0.25, lo=31, vel=0.8, gate=0.8, growl=1.3)
    s.bass('count', 'fm_bass', 16, c, 'R-----1---R-----5---', step=0.25, lo=31, vel=0.7, gate=0.9)
    s.bass('count', 'fm_bass', 24, d, 'R.1.R.1.R.1.R.1.R.8.', step=0.25, lo=31, vel=0.84, gate=0.8, growl=1.4)
    s.arp('toccata', 'organ', 0, a, '01A201A201A2A210A210', vel=0.55, lo=60, hi=79, gate=0.85)
    s.arp('toccata', 'organ', 8, b, 'A210A2103210A210ABA2', vel=0.58, lo=60, hi=79, gate=0.85)
    s.arp('toccata', 'organ', 24, d, 'ABA2A210ABA2A210ABCB', vel=0.6, lo=60, hi=79, gate=0.85)
    s.comp('verdict', 'fm_brass', 0, a, [(0, 1.2, 1.0), (3, 0.5, 0.8)], vel=0.62, lo=48, hi=65, voices=3)
    s.comp('verdict', 'choir', 8, b, [(0, 2.7, 1.0), (3, 1.8, 0.9)], vel=0.7, lo=55, hi=74, voices=4, attack=0.06)
    s.comp('verdict', 'bowed', 16, c, [(0, 4.8, 0.9)], vel=0.6, lo=48, hi=67, voices=3)
    s.comp('verdict', 'fm_brass', 24, d, [(0, 2.6, 1.0), (3, 1.6, 1.0)], vel=0.72, lo=48, hi=67, voices=4)


def build():
    s = Song('mainframe', 100, 28, beats=5, seed=61, room='cathedral', wow=(4, 1), warmth=1.2, delay_beats=(1.0, 1.5))
    parts = (s.changes(0, A), s.changes(8, B), s.changes(16, C), s.changes(24, D))
    _calm(s, *parts)
    _combat(s, *parts)
    return s
