"""Intent, resource, map node and card type icons. Free-standing ink shapes with one accent."""
from kit import *
from status_icons import BOLT, hourglass


def flat(*shapes):
    return unhalo(shapes)


def question(cx, cy, k, w, ink, accent, halo=True):
    p = lambda x, y: f"{num(cx + x * k)} {num(cy + y * k)}"
    hook = f"M{p(-11, -11)} C{p(-11, -25)} {p(12, -25)} {p(12, -10)} C{p(12, 0)} {p(0, 0)} {p(0, 10)}"
    return [line(hook, w, ink, halo), dot(cx, cy + 22 * k, w * 0.62, accent, halo=halo)]


def bricks(rows, y0):
    out = []
    for i in range(rows):
        y = y0 + i * 14
        cells = ((9, 29), (33, 55)) if i % 2 == 0 else ((9, 18), (22, 42), (46, 55))
        out += [rect(a, y, b, y + 10, 1, TEAL, halo=False) for a, b in cells]
    return [rect(5, y0 - 4, 59, y0 + rows * 14, 3)] + out


def monitor(x0, y0, x1, y1, screen=PAPER, pad=6):
    return [rect(x0, y0, x1, y1, 5), rect(x0 + pad, y0 + pad, x1 - pad, y1 - pad - 1, 2, screen, halo=False)]


def split_wall(x0, x1):
    """A wall seen end-on with a hole knocked through the middle: what a piercing attack leaves."""
    out = []
    for y0, y1 in ((4, 23), (41, 60)):
        middle = (y0 + y1) / 2
        out += [rect(x0, y0, x1, y1, 2), *flat(rect(x0 + 4, y0 + 4, x1 - 4, middle - 1, 0.5, TEAL),
                                               rect(x0 + 4, middle + 2, x1 - 4, y1 - 4, 0.5, TEAL))]
    return out


def intents():
    return {
        "intent_attack": [poly(star(25, 39, 20.5, 12, 9, -100), OXBLOOD), *arrow(55, 9, 23, 41, 10, 15, INK, edge=PAPER)],
        "intent_attack_flat": [poly(star(17, 32, 16, 9.5, 9, -100), OXBLOOD), *split_wall(33, 51),
                               *arrow(60, 32, 13, 32, 10, 14, INK, edge=PAPER)],
        "intent_firewall": [*bricks(2, 34), *arrow(32, 27, 32, 4, 9, 13)],
        "intent_buff": buff(poly([(32, 11), (49, 29), (39, 29), (39, 41), (25, 41), (25, 29), (15, 29)]),
                            rect(22, 46, 42, 53, 2, ORANGE)),
        "intent_debuff": debuff(poly([(32, 53), (49, 35), (39, 35), (39, 23), (25, 23), (25, 35), (15, 35)], PAPER),
                                rect(22, 11, 42, 18, 2, ORANGE)),
        "intent_junk": [rect(17, 8, 49, 54, 4, INK, turn="rotate(14 32 32)"),
                        rect(13, 9, 45, 55, 4, PAPER, INK, 5, turn="rotate(-8 32 32)"),
                        line("M20 23 L37 41 M37 23 L20 41", 8, ORANGE, False, "rotate(-8 32 32)")],
        "intent_summon": [*monitor(6, 7, 58, 46), poly([(24, 47), (40, 47), (46, 57), (18, 57)]),
                          *flat(line("M32 17 V35 M23 26 H41", 7, ORANGE))],
        "intent_heal": [path("M23 8 H41 V23 H56 V41 H41 V56 H23 V41 H8 V23 H23 Z", GREEN, INK, 6)],
        "intent_steal": [line("M16 36 V24 A16 16 0 0 1 48 24 V36", 14), *flat(
            line("M16 36 V37 M48 36 V37", 14, INK), rect(9, 33, 23, 43, 1, ORANGE), rect(41, 33, 55, 43, 1, ORANGE)),
            rect(9, 50, 17, 58, 1), rect(28, 47, 36, 55, 1), rect(47, 50, 55, 58, 1)],
        "intent_charge": [rect(23, 4, 41, 14, 2), rect(12, 11, 52, 60, 5),
                          *flat(rect(18, 17, 46, 54, 2, PAPER), rect(21, 43, 43, 51, 1, ORANGE),
                                rect(21, 32, 43, 40, 1, ORANGE))],
        "intent_lag": hourglass(INK, PAPER),
        "intent_flee": [line("M33 38 L26 47 L15 47 M43 38 L49 46 L46 57 L53 57", 6.5),
                        *moved(monitor(21, 8, 57, 37, PAPER, 6), "rotate(6 39 23)"),
                        *flat(line("M42 20 V25 M49 21 V26", 4.5)),
                        line("M5 17 H14 M5 27 H14", 5.5, ORANGE), line("M7 37 H18", 5.5, ORANGE)],
        "intent_unknown": question(32, 32, 1.0, 11, INK, ORANGE),
    }


HEART = [".XX...XX.", "XhoX.XooX", "XoooXoooX", "XoooooooX", ".XoooooX.", "..XoooX..", "...XoX...", "....X...."]


def heart():
    """Stepped heart: ink block silhouette with a smaller oxblood one set in it."""
    cells = [(c, r, k) for r, row in enumerate(HEART) for c, k in enumerate(row)]
    box = lambda c, r, fill, halo: rect(5 + c * 6 - .1, 8 + r * 6 - .1, 11.1 + c * 6, 14.1 + r * 6, 0, fill, halo=halo)
    return ([box(c, r, INK, True) for c, r, k in cells if k != "."]
            + [box(c, r, OXBLOOD, False) for c, r, k in cells if k == "o"]
            + [box(c, r, PAPER, False) for c, r, k in cells if k == "h"])


def pile(y):
    """A squared-off stack of cards seen from the front corner."""
    top = lambda dy: [(32, y - 11 + dy), (57, y + dy), (32, y + 11 + dy), (7, y + dy)]
    return [poly(top(10), INK, 4), poly(top(4.5), PAPER, 4, halo=False), poly(top(0), INK, 3)]


def resources():
    wave = lambda x: f"M{x} 40 C{x - 9} 32 {x + 9} 24 {x} 16 C{x - 3} 13 {x - 3} 10 {x} 7"
    return {
        "cpu": [line("M20 6 V58 M32 6 V58 M44 6 V58 M6 20 H58 M6 32 H58 M6 44 H58", 5.5), rect(12, 12, 52, 52, 4),
                *flat(rect(21, 21, 43, 43, 2, AMBER))],
        "ram": [line("M12 44 V52 M20 44 V52 M38 44 V52 M46 44 V52 M54 44 V52", 5), rect(5, 14, 59, 45, 3, SOLDER, INK, 5),
                *flat(rect(11, 21, 22, 36, 1), rect(26.5, 21, 37.5, 36, 1), rect(42, 21, 53, 36, 1))],
        "heat": [line(wave(16), 6.5, ORANGE), line(wave(32), 6.5, ORANGE), line(wave(48), 6.5, ORANGE), rect(5, 47, 59, 57, 3)],
        "firewall": bricks(3, 13),
        "integrity": heart(),
        "storage": [rect(10, 5, 54, 59, 4), *flat(rect(16, 11, 48, 29, 1, YELLOWED), rect(16, 34, 48, 52, 1, YELLOWED),
                                                  rect(25, 17, 39, 23, 1), rect(25, 40, 39, 46, 1))],
        "scrap": [poly([polar(32, 32, 24, a) for a in range(0, 360, 60)], BRASS, 6, INK), *flat(dot(32, 32, 10, INK))],
        "disk": [path("M8 10 Q8 6 12 6 H48 L58 16 V54 Q58 58 54 58 H12 Q8 58 8 54 Z"),
                 *flat(rect(19, 6, 43, 23, 1, PAPER), rect(33, 9, 39, 20, 1), rect(16, 32, 50, 58, 1, ORANGE),
                       rect(22, 39, 44, 43, 0), rect(22, 48, 38, 52, 0))],
        "corruption": corrupted_card(),
        "overclock": [rect(25, 3, 39, 10, 2), rect(29, 8, 35, 16, 0), line("M51 15 L54 18", 7), dot(32, 37, 22),
                      *flat(poly([(36, 20), (20, 40), (30, 40), (27, 54), (44, 34), (34, 34)], ORANGE, 2.5))],
        "draw_pile": [*pile(39), *arrow(32, 40, 32, 4, 9, 13, TEAL, edge=PAPER)],
        "discard_pile": [path("M7 34 V56 H57 V34", None, INK, 8), rect(15, 45, 49, 51, 1), *arrow(32, 5, 32, 41, 10, 14, ORANGE)],
        "deleted_pile": [rect(18, 5, 46, 30, 2, PAPER, INK, 5), line("M14 42 V57 M23 42 V53 M32 42 V58 M41 42 V53 M50 42 V57", 5),
                         rect(5, 25, 59, 40, 3), *flat(rect(11, 30, 45, 35, 1, OXBLOOD), dot(52, 32.5, 2.6, ORANGE))],
        "deck": [rect(20, 12, 42, 46, 3, INK, INK, 3, turn="rotate(-20 32 62)"),
                 rect(22, 12, 44, 46, 3, INK, INK, 3, turn="rotate(20 32 62)"),
                 *flat(rect(17, 8, 47, 56, 4, PAPER)), rect(20, 11, 44, 53, 3, PAPER, INK, 5),
                 *flat(rect(26, 18, 38, 31, 1, ORANGE), line("M27 39 H37 M27 46 H33", 4.5))],
        "key_fragment": moved([path("M26 28 V41 L31 37 L38 43 V28 A15 15 0 1 0 26 28 Z", BRASS, INK, 5.5), *flat(dot(32, 14, 6, INK)),
                               path("M26 52 L31 48 L38 54 H49 V63 H26 Z", ORANGE, INK, 5.5)], "translate(1 -3) rotate(45 32 32)"),
        "clock": [dot(32, 32, 27), *flat(dot(32, 32, 19.5, PAPER), line("M32 32 V19", 6), line("M32 32 L41 38", 6, ORANGE), dot(32, 32, 4))],
    }


def corrupted_card():
    """A card printed in three strips that no longer line up, with the magenta plate slipped."""
    strips = ((14, 6, 20), (22, 24, 38), (11, 42, 58))
    ghosts = [rect(x + 6, a + 1, x + 36, b + 1, 1, MAGENTA) for x, a, b in strips]
    solid = [rect(x - 3, a - 1, x + 27, b - 1, 1) for x, a, b in strips]
    marks = [rect(16, 9, 32, 14, 0, PAPER), rect(25, 27, 41, 33, 0, PAPER), rect(14, 46, 24, 51, 0, PAPER)]
    return ghosts + solid + unhalo(marks)


def nodes():
    angry = lambda y, color: flat(poly([(19, y), (29, y + 5), (29, y + 9), (19, y + 9)], color, 1.5),
                                  poly([(45, y), (35, y + 5), (35, y + 9), (45, y + 9)], color, 1.5))
    return {
        "node_combat": [*monitor(5, 9, 59, 49), rect(17, 48, 47, 58, 2), *angry(20, INK),
                        *flat(line("M25 37 H39", 4.5, ORANGE))],
        "node_elite": [path("M16 20 C6 18 4 10 7 3 C11 10 17 11 23 13 Z M48 20 C58 18 60 10 57 3 C53 10 47 11 41 13 Z", INK, INK, 3),
                       rect(7, 13, 57, 51, 5), rect(17, 50, 47, 59, 2), *flat(rect(13, 19, 51, 45, 2, OXBLOOD)), *angry(23, PAPER),
                       *flat(poly([(22, 37), (27, 41), (32, 37), (37, 41), (42, 37)], None, 4, PAPER))],
        "node_boss": [poly([(8, 22), (8, 4), (20, 13), (32, 3), (44, 13), (56, 4), (56, 22)]), rect(5, 18, 59, 60, 3),
                      *flat(dot(32, 34, 11, PAPER), dot(32, 34, 6.5, ORANGE), rect(11, 50, 53, 55, 1, PAPER), rect(9, 24, 16, 44, 1, PAPER),
                            rect(48, 24, 55, 44, 1, PAPER))],
        "node_event": [rect(4, 7, 60, 57, 4), *flat(rect(10, 20, 54, 51, 1, PAPER), rect(46, 10, 53, 16, 1, PAPER),
                                                     *question(32, 34, 0.55, 6.5, TEAL, TEAL))],
        "node_shop": moved([path("M20 9 H56 Q59 9 59 12 V52 Q59 55 56 55 H20 L5 41 V23 Z", YELLOWED, INK, 5.5),
                            *flat(dot(17, 32, 5, INK), line("M31 21 V43 M50 21 V43", 6), line("M40.5 21 V43", 4.5))],
                           "translate(3.5 3.5) scale(.89) rotate(-12 32 32)"),
        "node_rest": [line("M21 24 V14 Q21 9 26 9 H38 Q43 9 43 14 V24", 7), rect(4, 21, 60, 56, 4),
                      *flat(rect(4, 35, 25, 39, 0, PAPER), rect(39, 35, 60, 39, 0, PAPER), rect(26, 31, 38, 44, 2, ORANGE))],
        "node_cache": [poly([(13, 28), (6, 18), (25, 10), (32, 22)], YELLOWED, 5, INK), poly([(51, 28), (58, 18), (39, 10), (32, 22)], YELLOWED, 5, INK),
                       rect(11, 27, 53, 57, 2, YELLOWED, INK, 5.5), *arrow(32, 52, 32, 32, 6, 9, INK)],
    }


def card_types():
    legs = "M22 27 L10 20 V12 M42 27 L54 20 V12 M20 37 H6 M44 37 H58 M22 46 L11 52 V59 M42 46 L53 52 V59"
    ring = lambda cx, cy, color: [dot(cx, cy, 14, None, color, 6), line(f"M{cx} {cy - 21} V{cy + 21} M{cx - 21} {cy} H{cx + 21}", 5, color)]
    ball = [(24, 7), (33, 12), (45, 7), (49, 17), (58, 22), (54, 33), (58, 45), (46, 48), (40, 57), (28, 53), (15, 57), (14, 45), (6, 37), (12, 28), (9, 16), (21, 17)]
    screwdriver = [rect(28, 26, 36, 60, 0), poly([(24, 54), (40, 54), (37, 66), (27, 66)], INK, 3),
                   rect(20.5, -5, 43.5, 28, 7, TEAL, INK, 5), *flat(line("M32 4 V19", 5))]
    return {
        "type_exploit": [line(legs, 5.5), line("M26 14 L20 5 M38 14 L44 5", 5), path("M21 19 A11 10 0 0 1 43 19 Z", INK, INK, 3),
                         path("M18 25 H46 V41 A14 17 0 0 1 18 41 Z", OXBLOOD, INK, 5), *flat(line("M32 25 V56", 5))],
        "type_utility": moved(screwdriver, "rotate(45 32 32)"),
        "type_process": [poly(gear(32, 32, 27, 20, 8), SOLDER, 5, INK), *flat(poly([(26, 21), (26, 43), (44, 32)], PAPER, 3))],
        "type_peripheral": [line("M24 8 V22 M40 8 V22", 7.5, COPPER), path("M12 21 H52 V30 C52 41 44 45 38 46 H26 C20 45 12 41 12 30 Z", INK, INK, 4),
                            line("M32 46 V59", 8), *flat(line("M22 30 H42", 4.5, PAPER))],
        "type_anomaly": [*ring(36, 36, MAGENTA), *ring(28, 28, INK)],
        "type_junk": [poly(ball, PAPER, 5, INK), *flat(poly([(54, 33), (58, 45), (46, 48), (40, 57), (28, 53), (33, 41)], PUTTY_DARK, 0), line("M21 17 L31 24 L27 34 M31 24 L42 21 M33 41 L45 36 M33 41 L23 45", 4))],
    }


FIT = {"key_fragment": 0.89, "type_utility": 0.82, "intent_steal": 0.9, "draw_pile": 0.9, "node_elite": 0.9, "node_shop": 0.95, "intent_attack_flat": 0.86, "type_peripheral": 0.9, **{k: 0.94 for k in (
    "intent_attack", "intent_firewall", "intent_flee", "intent_unknown", "cpu", "ram", "overclock",
    "discard_pile", "deleted_pile", "deck", "node_boss", "node_cache", "type_exploit",
    "type_process", "type_anomaly", "type_junk")}}


def fitted(shapes, scale):
    """Pulls an icon in from the canvas edge so its die-cut border is not cropped."""
    return moved(shapes, f"translate({num(32 - 32 * scale)} {num(32 - 32 * scale)}) scale({scale})")


def icons():
    drawn = {**intents(), **resources(), **nodes(), **card_types()}
    return {**drawn, **{k: fitted(drawn[k], scale) for k, scale in FIT.items()}}
