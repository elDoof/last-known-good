"""The 18 status icons. Buffs: ink on a light round key. Debuffs: paper on a dark cut-corner label."""
from kit import *

SHIELD = "M32 11 L51 17 V31 C51 42 43 50 32 55 C21 50 13 42 13 31 V17 Z"
BOLT = [(37, 11), (17, 36), (29, 36), (25, 54), (47, 27), (35, 27)]


def wrench(cx=32, top=9, bottom=55, head=13, jaw=5, half=5.5):
    """Open-ended spanner, upright, jaw at the top."""
    cy = top + head
    left = [polar(cx, cy, head, a) for a in range(248, 114, -12)]
    right = [polar(cx, cy, head, a) for a in range(66, -69, -12)]
    jaw_pts = [(cx + jaw, cy - head + 1.5), (cx + jaw, cy), (cx, cy + jaw), (cx - jaw, cy), (cx - jaw, cy - head + 1.5)]
    return left + [(cx - half, cy + head), (cx - half, bottom), (cx + half, bottom), (cx + half, cy + head)] + right + jaw_pts


def buffs():
    return {
        "voltage": buff(poly(BOLT, AMBER, 5, INK)),
        "shielding": buff(path(SHIELD, TEAL, INK, 5), line("M32 23 V43 M22 33 H42", 7, PAPER)),
        "phase": buff(*[arc(32, 32, 18, a + 14, a + 76, 6) for a in (-90, 0, 90, 180)],
                      *arrow(9, 32, 55, 32, 7, 11, TEAL, edge=PAPER)),
        # A closed eye: nobody is looking.
        "stealth": buff(line("M17 36 L12 45 M32 40 V52 M47 36 L52 45", 6),
                        path("M11 28 Q32 6 53 28 Q32 50 11 28 Z", TEAL, INK, 5.5)),
        "retaliate": buff(line("M50 19 H27 A12 12 0 0 0 27 43 H34", 8), *arrow(26, 43, 55, 43, 8, 13, ORANGE, edge=PAPER)),
        # A ceramic power line insulator: rod and three discs.
        "insulated": buff(rect(27, 9, 37, 55, 2), rect(16, 14, 48, 23, 4.5, TEAL),
                          rect(13, 27.5, 51, 36.5, 4.5, TEAL), rect(16, 41, 48, 50, 4.5, TEAL)),
        "repair": buff(poly(wrench(), INK, 2, turn="rotate(40 32 32)"),
                       line("M20 14 V30 M12 22 H28", 7, SOLDER)),
        "fork": buff(line("M32 54 V42 L19 31 V24", 7), line("M32 42 L45 31 V24", 7, ORANGE),
                     poly([(19, 11), (10, 24), (28, 24)]), poly([(45, 11), (36, 24), (54, 24)], ORANGE)),
        "overvolt": buff(arc(32, 40, 19, 180, 292, 8), arc(32, 40, 19, 312, 360, 8, ORANGE),
                         line("M32 40 L42 26", 6), dot(32, 40, 6.5), rect(14, 48, 50, 53, 2)),
        "hardened": buff(path("M14 39 C14 23 21 16 32 16 C43 16 50 23 50 39 Z", INK, INK, 3),
                         rect(26, 12, 38, 37, 4, BRASS, INK, 4), rect(9, 39, 55, 48, 4)),
    }


def debuffs():
    return {
        "exposed": debuff(dot(32, 32, 16, None, PAPER, 5.5),
                          line("M32 10 V22 M32 42 V54 M10 32 H22 M42 32 H54", 5.5, PAPER), dot(32, 32, 5.5, ORANGE)),
        "throttled": debuff(*arrow(10, 32, 55, 32, 7, 10, PAPER),
                            poly([(19, 12), (39, 12), (29, 25)], ORANGE), poly([(19, 52), (39, 52), (29, 39)], ORANGE)),
        "leaky": debuff(path("M32 9 L51 15 V28 C51 40 43 48 32 53 C21 48 13 40 13 28 V15 Z", PAPER),
                        line("M37 10 L30 18 L37 24", 4.5),
                        path("M32 27 C38 36 42 40 42 46 A10 10 0 0 1 22 46 C22 40 26 36 32 27 Z", TEAL, INK, 5)),
        "infection": debuff(*[line(f"M32 32 L{num(polar(32, 32, 19, a)[0])} {num(polar(32, 32, 19, a)[1])}", 5, GREEN)
                              for a in range(0, 360, 45)],
                            *[dot(*polar(32, 32, 20, a), 4.4, GREEN) for a in range(0, 360, 45)],
                            dot(32, 32, 13, GREEN), dot(28, 28, 4), dot(37, 34, 3.2), dot(29, 38, 2.4)),
        "lag": debuff(*hourglass(PAPER, INK)),
        "backdoor": debuff(path("M20 53 V12 H46 V53", None, PAPER, 6),
                           poly([(20, 13), (36, 20), (36, 57), (20, 51)], ORANGE, 2), dot(31, 38, 2.8)),
        "spoofed": debuff(dot(21, 25, 9, None, PAPER, 5.5), dot(43, 25, 9, None, PAPER, 5.5),
                          line("M29 24 H35 M12 23 L9 20 M52 23 L55 20", 5, PAPER),
                          path("M32 42 C28 36 18 37 11 48 C19 52 28 52 32 47 C36 52 45 52 53 48 C46 37 36 36 32 42 Z", AMBER, AMBER, 2)),
        "encrypted": debuff(line("M21 30 V22 A11 11 0 0 1 43 22 V30", 6.5, PAPER),
                            rect(12, 28, 52, 52, 4, AMBER), dot(21, 40, 3.6), dot(32, 40, 3.6), dot(43, 40, 3.6)),
    }


def hourglass(ink, glass):
    """Shared by the Lag status and the Lag intent so they read as the same thing."""
    return [path("M19 13 H45 V20 L36 32 L45 44 V51 H19 V44 L28 32 L19 20 Z", glass, ink, 5),
            poly([(25, 21), (39, 21), (32, 29)], AMBER, 2, halo=False),
            poly([(23, 47), (41, 47), (32, 38)], AMBER, 2, halo=False),
            rect(13, 9, 51, 15, 2, ink), rect(13, 49, 51, 55, 2, ink)]


def icons():
    return {**buffs(), **debuffs()}
