"""Macro Thug: a mechanical keyboard with shoulders. It knows one combination, and it is written on its knuckles."""
import math

import kit as k

SHOT = dict(az=26, el=6)
P = k.Pose(x=9, y=-3, z=14, about=(0, 0, .60))


def build():
    m = k.Model("macro_thug", "enemy")
    m.part("body", (0, .02, .66), pose=P).add(_torso(), _keys(), _chain(), _back())
    _head(m)
    _arms(m)
    _legs(m)
    m.marker("fx_cast", P((.3, -.9, 1.1)))
    m.marker("fx_hit", P((0, -.3, 1.15)))
    return m


def _cap(char=None, w=.13, h=.13, mat="keycap", d=.075, ink="graphite", size=None):
    """One sculpted key standing out from the wall, legend facing you."""
    g = k.box(w, d, h, .016, 2, mat, taper=(1, 1)).at(0, -d / 2, 0) + k.box(w * .80, .010, h * .80, .010, 1, mat).at(0, -d - .003, .004)
    if char:
        s = size or min(h * .46, w * .80 / max(1, len(char) * .62))
        g += k.print_text(char, s, ink).at(0, -d - .0085, .004)
    return g


# ---------------------------------------------------------------- body
def _torso():
    """A heavy steel plate, folded once round something angry."""
    secs = ((.62, .40, .30, .03), (.80, .50, .36, .03), (1.02, .74, .42, .02), (1.24, .96, .44, .03), (1.42, .90, .38, .05), (1.52, .52, .28, .06))
    g = k.loft([(k.rect2(w, d, min(w, d) * .30, 3), (0, y, z)) for z, w, d, y in secs], "graphite", sharp=60)
    g += k.box(.44, .33, .11, .025, 2, "dark_steel").at(0, .03, .66) + k.slab(k.rect2(.56, .13, .02, 2), .06, .014, mat="keycap").at(0, -.135, .665)
    g += k.print_text("SPACE", .038, "graphite").at(0, -.196, .665)
    for s in (-1, 1):  # trapezius
        g += k.hull([(s * .10, -.05, 1.50), (s * .10, .16, 1.50), (s * .44, -.08, 1.40), (s * .44, .16, 1.40), (s * .12, -.02, 1.62), (s * .12, .12, 1.62)], .03, 2, "graphite")
    return g


def _keys():
    """Chest hair, qwerty."""
    rows = (("TYUIO", 1.355, .148), ("GHJKL", 1.205, .146), ("BNM", 1.055, .144), ("<>", .912, .140))
    g = k.Geo()
    for r, (chars, z, step) in enumerate(rows):
        n = len(chars)
        for i, c in enumerate(chars):
            x = (i - (n - 1) / 2) * step + (.02 if r == 1 else 0)
            if c in "UH":  # knocked out in a disagreement
                g += (k.box(.085, .03, .085, .006, 1, "dark_steel") + k.box(.030, .035, .030, 0, 1, "orange").at(0, -.02, 0)).at(x, -.185 + .025 * abs(i - (n - 1) / 2), z)
                continue
            mat = "oxblood" if c == "K" else "keycap_dark" if c in "<>" else "yellowed" if c in "GO" else "keycap"
            cap = _cap(c, .128, .128, mat, .072, "label" if mat in ("oxblood", "keycap_dark") else "graphite")
            bulge = -.172 + .075 * (abs(x) / .36) ** 2 + (.030 if r == 3 else .012 if r == 2 else 0)
            g += cap.rot(x=(-6, 2, 9, 13)[r], z=x * 42).at(x, bulge, z)
    return g


def _chain():
    """Coiled lead, worn loose, with the plug as a medal."""
    pts = [(-.20, .04, 1.58), (-.25, -.13, 1.49), (-.14, -.268, 1.37), (.02, -.300, 1.300), (.18, -.262, 1.38), (.27, -.12, 1.50), (.21, .04, 1.58)]
    g = k.coil_along(pts, .020, 46, .012, "oxblood", "oxblood", 6, 4, sub=5)
    return g + (k.box(.075, .045, .085, .010, 1, "graphite") + k.box(.050, .024, .050, 0, 1, "steel").at(0, 0, -.060) + k.disc(.012, "brass", 8).at(0, -.0225, .012)).rot(y=-6).at(.025, -.318, 1.235)


def _back():
    g = k.label(.34, .20, "ANTI GHOST", bar="oxblood", lines=3, seed=7).face("back").rot(x=-2).at(0, .252, 1.22) + k.Geo.join(k.pad(.032, .022).stand("back").at(s * .36, .225, 1.22) for s in (-1, 1))
    return g + k.cable((0, .24, 1.02), (.10, .30, .74), .016, a_dir=(0, .16, -.04), b_dir=(-.04, .08, .14), mat="rubber", seg=7, n=10)


# ---------------------------------------------------------------- head
def _head(m):
    """Very small, for the look of it. ESC, and it will not."""
    pose = k.Pose(x=2, y=4, z=4, move=(0, -.13, 1.625))
    lean = lambda g: P(pose(g))  # noqa: E731
    h = m.part("head", lean((0, .06, -.10)), "body")
    f = -.150
    g = k.box(.33, .30, .27, .030, 3, "oxblood", taper=(.80, .80), shift=(0, .02)).at(0, 0, .02) + k.box(.24, .22, .020, .008, 1, "oxblood").at(0, .02, .160) + k.print_text("ESC", .080, "label").face("top").at(0, .02, .1705)
    g += k.cyl(.085, .10, .012, 14, "dark_steel").at(0, .05, -.21) + k.box(.36, .27, .07, .016, 2, "graphite").at(0, .005, -.135)
    g += k.quad(.26, .080, "black_glass").rot(x=-4).at(0, f + .003, .040)
    # underbite
    g += k.teeth(.17, 5, .042, .022, "bone", .2, 3).at(-.005, f - .004, -.103) + k.quad(.20, .014, "black_glass").at(0, f - .002, -.085)
    g += k.tape_strip(.085, .034, "yellowed", 3).rot(y=-34).at(.115, f + .004, -.035)
    h.add(lean(g))
    e = m.part("eye_pair", lean((0, f, .04)), "head")
    for s in (-1, 1):
        q = k.slab([(-.046, -.020), (.050, -.024), (.050, .004), (-.046, .020)], .008, .002, mat="led_amber", back=False).at(0, -.002, 0)
        brow = k.slab([(-.070, .026), (.075, -.004), (.075, .040), (-.070, .062)], .030, .008, mat="oxblood", back=False)
        q = q + brow
        e.add(lean((q if s < 0 else q.mirror()).at(s * .066, f + .002, .040)))


# ---------------------------------------------------------------- arms
def _fist(caps, s):
    """Knuckles facing -Y, thumb tucked. Three keys, always in the same order."""
    g = k.box(.42, .30, .25, .055, 3, "graphite").at(0, .02, 0) + k.box(.36, .12, .17, .030, 2, "dark_steel").at(0, .19, 0)
    for i, (c, mat) in enumerate(caps):
        g += _cap(c, .138, .150, mat, .080, "label" if mat != "keycap" else "graphite", .056).at((i - 1) * .145, -.120, .035)
        g += k.box(.118, .10, .085, .026, 2, "graphite").at((i - 1) * .143, -.120, -.095)
    return g + k.segment((-s * .20, .05, -.06), (-s * .10, -.165, -.135), .042, .038, "graphite", "tube") + k.sphere(.040, 10, 7, "graphite").at(-s * .10, -.165, -.135)


def _arm(sh, el, wr):
    """Cable-wrapped, for grip and for effect."""
    g = k.sphere(.155, 16, 10, "graphite").at(*sh) + k.segment(sh, el, .105, .090, "graphite", "tube") + k.sphere(.100, 12, 8, "dark_steel").at(*el)
    d = tuple(wr[j] - el[j] for j in range(3))
    l = math.dist(el, wr)
    g += k.lathe([(.090, 0), (.120, l * .30), (.110, l * .70), (.085, l)], 16, "graphite", sharp=80).aim(d).at(*el)
    ends = [tuple(el[j] + d[j] * t for j in range(3)) for t in (.22, .50, .82)]
    return g + k.coil_along(ends, .112, 9, .016, "oxblood", "graphite", 12, 5, sub=4)


def _arms(m):
    # near fist, the one with the message
    sh, el, wr = (.50, .04, 1.34), (.80, .10, 1.00), (.70, -.34, 1.02)
    a = m.part("arm_L", sh, "body", pose=P)
    pad = _cap("SHIFT", .30, .20, "keycap_dark", .10, "label", .058).face("left").rot(y=-28).at(.555, .04, 1.42)
    a.add(_arm(sh, el, wr), pad, _fist((("CTRL", "oxblood"), ("ALT", "keycap"), ("DEL", "orange")), 1).rot(x=-6, y=4, z=26).at(wr[0] + .04, wr[1] - .16, wr[2] + .02))
    # far fist, cocked
    sh, el, wr = (-.50, .04, 1.34), (-.86, .12, 1.16), (-.74, -.20, 1.42)
    a = m.part("arm_R", sh, "body", pose=P)
    pad = _cap("SHIFT", .30, .20, "keycap_dark", .10, "label", .058).face("right").rot(y=28).at(-.555, .04, 1.42)
    a.add(_arm(sh, el, wr), pad, _fist((("ALT", "keycap"), ("F4", "keycap"), ("END", "oxblood")), -1).rot(x=-20, y=-8, z=8).at(wr[0] + .01, wr[1] - .15, wr[2] + .06))


def _legs(m):
    """Skipped, historically."""
    for name, s, y, yaw in (("leg_L", 1, -.16, 20), ("leg_R", -1, .10, -8)):
        hip, knee, ank = (s * .14, .03, .64), (s * .22, y - .05, .37), (s * .23, y, .13)
        g = k.limb([hip, knee, ank], .070, .88, "graphite", "dark_steel", "orange", style="tube") + k.foot(.21, .33, .13, "graphite").rz(yaw).at(ank[0], ank[1], 0)
        g += _cap("TAB" if s > 0 else "ALT", .17, .075, "keycap", .035, "graphite", .038).rot(x=-28).rz(yaw).at(ank[0] + s * .04, ank[1] - .150, .095)
        m.part(name, hip).add(g)
