"""Window buttons, small glyphs and input prompts."""
from kit import *


def flat(*shapes):
    return unhalo(shapes)


def glyphs(ink):
    """Bare one-colour glyphs. They sit on buttons, so they have no die-cut edge."""
    return {
        "win_close": flat(line("M16 16 L48 48 M48 16 L16 48", 11, ink)),
        "win_min": flat(rect(12, 42, 52, 53, 1, ink)),
        "win_max": flat(rect(13, 13, 51, 51, 1, None, ink, 6), rect(11, 11, 53, 23, 1, ink)),
        "arrow_left": flat(poly([(42, 10), (42, 54), (16, 32)], ink, 5)),
        "arrow_right": flat(poly([(22, 10), (22, 54), (48, 32)], ink, 5)),
        "check": flat(line("M11 34 L26 49 L53 16", 12, ink)),
        "cross": flat(line("M14 14 L50 50 M50 14 L14 50", 13, ink)),
        "lock": flat(line("M20 32 V21 A12 12 0 0 1 44 21 V32", 7.5, ink), rect(10, 29, 54, 57, 4, ink)),
        "info": flat(dot(32, 32, 27, ink)),
    }


def details(back):
    """Knock-outs drawn on top of the glyphs above."""
    return {
        "lock": flat(dot(32, 40, 4.5, back), line("M32 41 V49", 5, back)),
        "info": flat(dot(32, 18, 4.6, back), line("M27 28 H33 V46 M26 46 H40", 6.5, back)),
    }


LETTERS = {  # strokes on a 20 x 26 cell, origin at the centre
    "A": "M-9 12 L0 -12 L9 12 M-5.5 5 H5.5", "B": "M-7 -12 H1 A6 6 0 0 1 1 0 H-7 M1 0 H2 A6 6 0 0 1 2 12 H-7 V-12",
    "X": "M-8 -12 L8 12 M8 -12 L-8 12", "Y": "M-8 -12 L0 0 L8 -12 M0 0 V12",
    "L": "M-6 -12 V12 H7", "R": "M-7 12 V-12 H1 A6.5 6.5 0 0 1 1 1 H-7 M1 1 L8 12", "T": "M-8 -12 H8 M0 -12 V12",
}


def letter(ch, cx, cy, k=1.0, w=6.0, color=PAPER):
    return line(LETTERS[ch], w / k, color, False, f"translate({num(cx)} {num(cy)}) scale({num(k)})")


def pad_button(ch, color):
    return [dot(32, 32, 27), *flat(dot(32, 32, 22, None, color, 3.5)), letter(ch, 32, 32, 1.0, 6.5, color)]


def shoulder(text, d):
    return [path(d, INK, INK, 4), letter(text[0], 21, 34, 0.85, 6), letter(text[1], 43, 34, 0.85, 6)]


def mouse(side):
    left, right = "M30 7 H28 C16 7 9 15 9 27 V29 H30 Z", "M34 7 H36 C48 7 55 15 55 27 V29 H34 Z"
    body = "M28 7 H36 C48 7 55 15 55 27 V38 C55 50 45 58 32 58 C19 58 9 50 9 38 V27 C9 15 16 7 28 7 Z"
    return moved([path(body, INK, INK, 5), *flat(path("M12 34 H52 V38 C52 48 44 55 32 55 C20 55 12 48 12 38 Z", PAPER),
                                          path(left, ORANGE if side == "left" else PAPER),
                                          path(right, ORANGE if side == "right" else PAPER))],
                 "translate(1.6 1.6) scale(.95)")


def prompts():
    bumper = lambda flip: moved([path("M8 24 Q10 15 24 14 H52 Q58 14 58 20 V46 Q58 51 53 51 H11 Q6 51 6 46 Z", INK, INK, 4)],
                                "translate(64 0) scale(-1 1)" if flip else "translate(0 0)")
    trigger = lambda flip: moved([path("M20 6 H50 Q57 6 57 13 V52 Q57 58 51 58 H12 Q6 58 7 51 Q9 24 13 12 Q15 6 20 6 Z", INK, INK, 2)],
                                 "translate(64 0) scale(-1 1)" if flip else "translate(0 0)")
    pair = lambda text, y: [letter(text[0], 21, y, 0.85, 6), letter(text[1], 43, y, 0.85, 6)]
    cross = "M23 6 H41 V23 H58 V41 H41 V58 H23 V41 H6 V23 H23 Z"
    return {
        "pad_a": pad_button("A", GREEN), "pad_b": pad_button("B", ORANGE),
        "pad_x": pad_button("X", FROST), "pad_y": pad_button("Y", AMBER),
        "pad_lb": bumper(False) + pair("LB", 33), "pad_rb": bumper(True) + pair("RB", 33),
        "pad_lt": trigger(False) + pair("LT", 34), "pad_rt": trigger(True) + pair("RT", 34),
        "pad_start": [rect(4, 13, 60, 51, 19), *flat(line("M21 23 H43 M21 32 H43 M21 41 H43", 5, PAPER))],
        "pad_select": [rect(4, 13, 60, 51, 19), *flat(rect(29, 21, 45, 34, 1, None, PAPER, 4.5), rect(19, 29, 35, 42, 1, INK, PAPER, 4.5))],
        "pad_dpad": [path(cross, INK, INK, 4), *flat(poly([(32, 10), (38, 18), (26, 18)], PAPER, 2), poly([(32, 54), (38, 46), (26, 46)], PAPER, 2),
                     poly([(10, 32), (18, 26), (18, 38)], PAPER, 2), poly([(54, 32), (46, 26), (46, 38)], PAPER, 2))],
        "pad_stick": [dot(32, 32, 27), *flat(dot(32, 32, 20.5, PAPER), dot(32, 32, 15.5), arc(32, 32, 8, 180, 270, 4, PUTTY_DARK))],
        "key_blank": [rect(4, 4, 60, 60, 9), *flat(rect(8, 7, 56, 55, 6, PUTTY_DARK), rect(12, 8, 52, 47, 5, PUTTY_LIGHT))],
        "mouse_left": mouse("left"), "mouse_right": mouse("right"),
    }


def icons():
    """Dark glyphs, `_light` twins for dark surfaces, and the prompts."""
    dark, light = glyphs(INK), glyphs(PAPER)
    dark_top, light_top = details(PAPER), details(INK)
    return {**{k: v + dark_top.get(k, []) for k, v in dark.items()},
            **{f"{k}_light": v + light_top.get(k, []) for k, v in light.items()}, **prompts()}
