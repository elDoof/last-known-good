"""Miner Hog: an open-air rig, six graphics cards and an appetite. The snout was always a power socket."""
import math

import kit as k

SHOT = dict(az=34, el=9)
CARDS = (-.20, .16, .52)          # centres along the flank
SIDE = .335                       # flank distance from the spine
HEAD = k.Pose(x=6, y=-4, z=14, move=(.02, -.58, .92))


def build():
    m = k.Model("miner_hog", "enemy")
    m.part("body", (0, .16, .80)).add(_frame(), _flank(-1), _flank(1), _belly(), _back(), _loot())
    for i, y in enumerate(CARDS):
        m.part(f"fan_{i + 1}", (SIDE + .118, y, .87), "body", rot=(0, 0, 90)).add_local(_rotor())
    _head(m)
    _tail(m)
    _legs(m)
    m.marker("fx_cast", HEAD((0, -.5, -.05)))
    m.marker("fx_hit", (0, -.5, .9))
    return m


# ---------------------------------------------------------------- the rig
def _frame():
    """Aluminium extrusion, cut by someone in a hurry."""
    rail = k.box(.045, 1.24, .045, .006, 1, "steel")
    g = k.Geo.join(rail.at(s * .30, .17, z) for s in (-1, 1) for z in (.60, 1.13))
    for y in (-.42, .76):
        g += k.Geo.join(k.box(.045, .045, .56, .006, 1, "steel").at(s * .30, y, .865) for s in (-1, 1)) + k.Geo.join(k.box(.56, .045, .045, .006, 1, "steel").at(0, y, z) for z in (.60, 1.13))
    g += k.Geo.join(k.box(.07, .012, .07, .004, 1, "orange").at(s * .30, y - .028, z) + k.bolt(.012, .008, "dark_steel").stand("front").at(s * .30, y - .034, z) for s in (-1, 1) for y in (-.42,) for z in (.62, 1.11))
    return g


def _rotor(blades=9):
    return k.fan(.27, .04, blades, frame="graphite", blade="putty_dark", hub_label="label", thick=.005).only("rotor").at(0, .02, 0)


def _card(mat, seed):
    """One graphics card seen from the fan side. Upright, as nature did not intend."""
    g = k.slab(k.round2([(-.155, -.235), (.155, -.235), (.165, -.12), (.165, .20), (.12, .245), (-.165, .245), (-.165, -.12)], .02, 2), .105, .016, [k.circle2(.138, 20)], 1, mat)
    g += k.slab(k.circle2(.139, 24), .004, 0, mat="black_glass", back=False).at(0, -.030, 0) + k.box(.34, .016, .50, .004, 1, "pcb_green").at(0, .010, 0)
    g += k.Geo.join(k.box(.020, .010, .16, .003, 1, "orange" if seed == 1 else "graphite").rot(y=s * 28).at(s * .118, -.106, .165) for s in (-1, 1)) + k.quad(.18, .020, "led_amber", 0, -.190, .001).at(0, -.105, 0)
    return g + k.row(k.quad(.012, .020, "gold_pin", lift=.0186), 9, (.020, 0, 0)).at(0, 0, -.238)


def _flank(s):
    g = k.Geo()
    for i, y in enumerate(CARDS):
        c = _card(("graphite", "oxblood", "graphite")[i] if s > 0 else ("oxblood", "graphite", "putty_dark")[i], i)
        if s < 0:  # the far side does not turn
            c += _rotor(5).at(0, -.075, 0)
        g += c.face("left" if s > 0 else "right").at(s * SIDE, y, .87 + .012 * (i % 2))
    if s > 0:
        g += k.label(.24, .075, "PROOF OF PORK", bar="teal", lines=0, seed=2).face("left").rot(x=2).at(SIDE + .003, .17, 1.150) + k.box(.012, .30, .10, .003, 1, "steel").at(SIDE - .006, .17, 1.150)
    return g


def _belly():
    """Motherboard, risers, and everything it has eaten so far."""
    g = k.pcb(.50, 1.06, .018, "pcb_green", traces=10, parts=7, seed=14, back=True).face("top").at(0, .17, .60)
    for i, y in enumerate(CARDS):
        for s in (-1, 1):
            g += k.ribbon([(s * .28, y, .625), (s * .21, y, .60), (s * .12, y + .02, .655), (s * .05, y + .03, .63)], .13, 5, up=(0, 0, 1), stripe="oxblood", mat="graphite", sub=2)
    g += k.box(.30, .44, .20, .03, 2, "putty_dark").at(0, .30, .74) + k.psu(.26, .24, .15).rz(180).at(0, -.12, .63)
    g += k.bundle((.10, -.36, .72), (.24, .56, 1.08), ("oxblood", "brass", "graphite"), .010, .03, .16, seed=2)
    return g


def _back():
    """Bristles. Too hot to pat."""
    g = k.box(.30, 1.05, .05, .010, 1, "dark_steel").at(0, .18, 1.17) + k.box(.18, .98, .030, 0, 1, "led_amber").at(0, .18, 1.205)
    for i in range(22):
        y = -.32 + i * .048
        h = .17 + .085 * math.sin(math.pi * min(1, (i + 3) / 15)) + .018 * (i % 2)
        fin = k.slab([(-.150, 0), (.150, 0), (.125, h * .72), (.04, h), (-.04, h), (-.125, h * .72)], .010, 0, seg=1, mat="steel" if i % 5 else "copper")
        g += fin.rot(x=-10 - i * .5).at(0, y, 1.185)
    return g


def _loot():
    """Eight at a time."""
    g = k.Geo()
    for i, (x, y, z, rx, ry) in enumerate(((.20, -1.00, 0, 0, 0), (.33, -.93, 0, 0, 0), (.25, -.93, .022, 5, 4), (.10, -1.08, 0, 0, 0), (.42, -1.06, 0, 0, 0), (.24, -.98, .046, -4, 6), (-.06, -.98, 0, 0, 0))):
        g += k.cyl(.060, .021, .004, 14, "gold_pin" if i % 3 else "copper").rot(x=rx, y=ry).at(x, y, z)
    return g + k.cyl(.060, .021, .004, 14, "gold_pin").rot(x=72, z=24).at(.44, -.93, .062)


# ---------------------------------------------------------------- the pig
def _head(m):
    h = m.part("head", HEAD((0, .16, .02)), "body")
    g = k.box(.50, .36, .42, .045, 3, "putty", taper=(.88, .90)).at(0, 0, 0) + k.box(.44, .10, .36, .02, 2, "dark_steel").at(0, .20, 0) + k.cyl(.15, .20, .02, 16, "graphite").stand("back").at(0, .16, .0)
    # snout: earthed socket, two holes, no questions
    g += k.lathe([(.165, 0), (.170, .03), (.150, .13), (.160, .15), (.160, .19), (.140, .205), (.118, .20), (.112, .150), (0, .150)], 28, ["putty_dark", "putty_dark", "putty_dark", "lavender", "lavender", "lavender", "graphite", "graphite"], edge=(4, 5), sharp=50).scale(1.12, .92, 1).stand("front").at(0, -.165, -.055)
    g += k.Geo.join(k.disc(.028, "black_glass", 14, .001).at(s * .056, -.3155, -.055) + k.torus(.029, .006, 14, 5, "steel").stand("front").at(s * .056, -.316, -.055) for s in (-1, 1)) + k.Geo.join(k.box(.030, .03, .012, .002, 1, "brass").at(0, -.325, z) for z in (-.155, .045))
    g += k.grille(.105, 4, "putty").face("left").rot(y=-3).at(.236, .0, .02) + k.rocker(.05, .075).face("right").at(-.238, -.02, .06) + k.label(.16, .10, "650 W", lines=1, bar="oxblood", seed=5).face("left").rot(y=-3).at(.232, .11, .155).at(0, -.09, -.005)
    for s in (-1, 1):  # riser-card ears
        ear = k.slab([(-.085, 0), (.085, 0), (.105, .13), (.02, .29), (-.05, .22)], .016, .004, mat="pcb_green") + k.row(k.quad(.013, .026, "gold_pin", lift=.0168), 6, (.022, 0, 0)).at(0, 0, .020) + k.quad(.075, .045, "graphite", .015, .105, .0170) + k.quad(.040, .030, "graphite", .02, .175, .0170)
        ear = ear if s > 0 else ear.mirror()
        g += ear.rot(x=52, y=s * 24, z=s * 12).at(s * .165, -.02, .190)
        g += (k.plug(.030, .13, "graphite", "gold_pin").rx(180).at(0, 0, .13)).rot(x=20, y=s * 16).at(s * .172, -.255, -.135)
    h.add(HEAD(g))
    e = m.part("eye_pair", HEAD((0, -.17, .115)), "head")
    for s in (-1, 1):
        eye = k.cyl(.058, .020, .006, 18, "graphite").stand("front") + k.slab([(-.036, -.018), (.036, -.026), (.036, .010), (-.036, .026)], .026, .004, mat="led_red", back=False)
        brow = k.slab([(-.068, .038), (.068, .008), (.068, .042), (-.068, .070)], .036, .008, mat="putty_dark", back=False)
        q = eye + brow
        e.add(HEAD((q if s < 0 else q.mirror()).rot(x=-4, y=0).at(s * .135, -.172, .125)))
    hinge = (0, .04, -.17)
    j = m.part("jaw", HEAD(hinge), "head")
    tray = k.box(.40, .40, .085, .025, 2, "putty_dark").at(0, -.10, -.235) + k.quad(.32, .30, "black_glass").face("top").at(0, -.12, -.1915) + k.teeth(.32, 6, .055, .025, "bone", .3, 4).at(0, -.285, -.200)
    tray += k.Geo.join(k.cyl(.055, .019, .004, 14, "gold_pin" if i != 2 else "copper").rot(x=18 * math.sin(i * 2), y=20 * math.cos(i)).at(-.11 + i * .055, -.17 + .05 * (i % 2), -.170 + .012 * (i % 3)) for i in range(5))
    j.add(HEAD(tray.rot(x=9, about=hinge)))


def _tail(m):
    """Curly from the box."""
    t = m.part("tail_curl", (0, .78, 1.06), "body")
    pts = [(0, .78, 1.06), (0, .86, 1.08)] + [(.075 * math.sin(i * .95), .90 + i * .017, 1.12 + .075 * math.cos(i * .95)) for i in range(1, 15)]
    t.add(k.tube(pts, .017, 7, "oxblood", 3), k.plug(.022, .08, "graphite").rx(180).at(0, 0, .08).aim((.4, 1, .5)).at(*pts[-1]), k.cyl(.035, .03, .006, 10, "graphite").stand("back").at(0, .775, 1.06))


def _legs(m):
    """Trotters, anti-slip."""
    for name, s, y, st in (("leg_FL", 1, -.34, -.05), ("leg_FR", -1, -.34, .05), ("leg_BL", 1, .66, .04), ("leg_BR", -1, .66, -.03)):
        hip, knee, ank = (s * .27, y, .62), (s * .30, y + (-.05 if y < 0 else .08), .36), (s * .28, y + st, .13)
        g = k.joint(.070, .13, "graphite", "orange").at(*hip) + k.segment(hip, knee, .060, .050, "steel", "box") + k.joint(.052, .11, "dark_steel", "steel").at(*knee) + k.segment(knee, ank, .046, .040, "steel", "box")
        hoof = k.lathe([(.082, 0), (.088, .03), (.066, .13), (.040, .15)], 12, "rubber", edge=(1,), sharp=50) + k.box(.012, .06, .10, 0, 1, "graphite").at(0, -.058, .055)
        m.part(name, hip).add(g + hoof.at(ank[0], ank[1], 0))
