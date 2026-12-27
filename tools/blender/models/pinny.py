"""PINNY: a drawing pin with opinions, stuck in your desktop. It only wants to help. It has never been dismissed."""
import math

import kit as k

from models import _common as c

SHOT = dict(az=22, el=5, lens=62)
R, ZF = .80, 2.98                                       # head drum: radius and the height of the face
CHIN = .362                                             # half the width of the hinged part of the grin
P = k.Pose(x=9, y=-6, z=13, about=(0, 0, .2))           # leaning over your shoulder


def build():
    m = k.Model("pinny", "boss")
    m.part("body", (0, 0, .5), pose=P).add(_needle(), _plastic(), _impaled(), _bow_tie(), _badge(), _back())
    _desk(m)
    _face(m)
    _bulb(m)
    _bubble_arm(m)
    _poke_arm(m)
    m.marker("fx_cast", P((0, -1.3, 2.9)))
    m.marker("fx_hit", P((0, -.85, 2.8)))
    return m


# ---------------------------------------------------------------- the pin
def _needle():
    g = k.lathe([(0, .02), (.020, .16), (.052, .50), (.060, 1.30), (.060, 1.86)], 18, "steel", sharp=60)
    return g + k.lathe([(.075, 1.62), (.11, 1.66), (.11, 1.74), (.18, 1.80)], 20, "dark_steel", sharp=40)


def _plastic():
    """One moulding, 1997, colour: attention. The seam runs down the side."""
    prof = [(.10, 1.76), (.60, 1.76), (.70, 1.79), (.73, 1.85), (.70, 1.91), (.58, 1.95), (.42, 2.04), (.36, 2.16), (.40, 2.28), (.58, 2.38), (.755, 2.47), (.80, 2.56),
            (.805, 3.00), (.80, 3.36), (.86, 3.40), (.905, 3.46), (.905, 3.56), (.86, 3.63), (.70, 3.69), (.40, 3.735), (0, 3.75)]
    g = k.lathe(prof, 48, "orange", sharp=60, edge=(1, 2, 3, 4, 13, 14, 16, 17))
    for a in (90, -90):                                 # mould seam and sprue marks
        g += k.box(.012, .010, .84, .003, 1, "orange").at(0, -R - .003, 2.96).rz(a + 14)
    ring = k.lathe([(.815, 3.355), (.822, 3.37), (.815, 3.385)], 48, "oxblood", sharp=80)
    scuff = k.Geo.join(k.quad(.05, w, "oxblood", 0, 0, .001).ry(r).at(0, -R - .003, z).rz(a) for a, z, w, r in ((62, 2.62, .16, 30), (66, 2.66, .11, 24), (-70, 3.20, .14, -40)))
    return g + ring + scuff + k.print_text("MADE TO HELP", .05, "oxblood").at(0, -R - .002, 2.50).rz(48)


def _back():
    """Battery hatch, screws, and the switch somebody taped to ON."""
    g = k.slab(k.rect2(.46, .52, .04, 3), .02, .006, mat="orange", back=False) + k.screws(.38, .44, .020, "steel", "cross", skip=(2,)).at(0, -.02, 0)
    g += k.print_text("4 x D", .07, "oxblood").at(0, -.021, .06) + k.slots(.26, .10, 6, "oxblood").at(0, -.0205, -.12)
    sw = k.rocker(.07, .12, True) + k.tape_strip(.24, .10, "yellowed", 3).ry(12).at(0, -.030, 0) + k.print_text("ON", .05, "graphite").at(-.13, 0, .09)
    return (g.at(0, -R + .012, 3.02) + sw.at(0, -R - .002, 2.62).rz(24)).rz(180)


def _impaled():
    """Things it has tidied up for you: two of your cards, a process, a floppy, and tomorrow's reminders."""
    g = k.Geo()
    specs = (("card", 1.46, 24, 7, "oxblood"), ("card", 1.34, -38, -9, "teal"), ("chip", 1.16, 12, 5, None), ("floppy", 1.00, 66, -6, "lavender"), ("note", .84, -20, 10, "yellowed"), ("note", .76, 30, -7, "bone"))
    for kind, z, yaw, tip, col in specs:
        if kind == "card":
            q = k.slab(k.rect2(.40, .56, .035, 3), .022, .006, mat="putty") + k.quad(.32, .24, col, 0, .10, .0225) + k.quad(.32, .17, "paper", 0, -.15, .0225)
            q += k.Geo.join(k.quad(.24, .014, "graphite", 0, -.10 - i * .04, .0235) for i in range(3))
        elif kind == "chip":
            q = k.chip_dip(16, .46, .22, .075, "graphite", text="TASK 14").rx(90).at(0, -.02, 0)
        elif kind == "floppy":
            q = k.floppy(.40, col)
        else:
            q = k.slab(k.rect2(.38, .38, .006, 1), .008, 0, mat=col) + k.Geo.join(k.quad(.26 - i * .03, .016, "graphite", -.01, .10 - i * .055, .0092) for i in range(4))
        g += q.face("top").rot(x=tip, y=tip * .6, z=yaw).at(.05 * math.cos(yaw), .04 * math.sin(yaw), z)
    return g


def _bow_tie():
    wing = k.hull([(.02, 0, -.035), (.02, 0, .035), (.26, .02, -.13), (.26, .02, .13), (.02, -.06, -.03), (.02, -.06, .03), (.25, -.05, -.115), (.25, -.05, .115)], .022, 2, "teal")
    fold = k.quad(.13, .010, "graphite", lift=.062)
    g = wing.both() + (fold.ry(-14).at(.12, 0, .02) + fold.ry(14).at(.12, 0, -.02)).both() + k.box(.085, .09, .10, .024, 2, "teal").at(0, -.035, 0)
    dots = k.Geo.join(k.disc(.014, "bone", 8, .0655).at(x, .006, z) for x, z in ((.17, .055), (.19, -.05), (.225, .01), (-.17, .055), (-.19, -.05), (-.225, .01)))
    return (g + dots).scale(1.12).at(0, -.40, 2.165)


def _badge():
    g = k.label(.34, .20, "PINNY", bar="teal", lines=1, seed=3, ink="graphite") + k.print_text("HERE TO HELP", .030, "paper").at(0, -.0024, .071)
    return g.rot(x=-16, y=5).at(0, -.735, 1.853).rz(26)


# ---------------------------------------------------------------- desk
def _desk(m):
    """A torn-off corner of the desktop, in cork, and the smaller pins that came first."""
    o = [(-1.02, -.80), (.58, -.88), (.98, -.70), (1.06, .10), (.92, .66), (.30, .78), (-.42, .72), (-1.00, .56), (-1.10, -.10)]
    g = k.slab(k.round2(o, .10, 3), .15, .03, mat="sepia").face("top").at(0, 0, .0)
    d = m.part("leg_desk", (0, 0, 0))
    lo = g.bounds()[0][2]
    g = g.at(0, 0, -lo)
    rng = __import__("random").Random(3)
    g += k.Geo.join(k.disc(rng.uniform(.010, .026), rng.choice(("card_stock", "graphite", "card_stock")), 6, .001).face("top").at(rng.uniform(-.9, .85), rng.uniform(-.68, .55), .15) for _ in range(46))
    notes = (((-.62, -.44), 18, "paper", "REMINDER", "teal"), ((.60, -.42), -14, "yellowed", "TIP 412", "oxblood"), ((-.55, .28), -30, "bone", "TIP 413", "teal"), ((.62, .30), 24, "lavender", "TO DO", "graphite"))
    for (x, y), yaw, col, txt, pin in notes:
        n = k.slab(k.rect2(.44, .36, .008, 1), .008, 0, mat=col) + k.print_text(txt, .066, "graphite").at(0, -.0082, .09) + k.Geo.join(k.quad(.30 - i * .05, .014, "graphite", -.02, .02 - i * .05, .0092) for i in range(3))
        g += n.face("top").rz(yaw).at(x, y, .151) + _small_pin(pin).rot(x=8, y=yaw * .5).at(x + .02, y + .12, .16)
    d.add(g)


def _small_pin(mat):
    """Its ancestors. They only held paper."""
    return k.lathe([(.006, 0), (.008, .07), (.055, .072), (.058, .085), (.028, .11), (.026, .16), (.052, .18), (.055, .20), (0, .208)], 14, ["steel", mat, mat, mat, mat, mat, mat, mat], sharp=50)


# ---------------------------------------------------------------- face
def _smile(x):
    """Lower lip curve of a grin that goes on slightly too long."""
    return ZF - .36 + .34 * (abs(x) / .62) ** 2.3


def _face(m):
    b = m.parts["body"]
    xs = c.spread(-.62, .62, 25)
    up = lambda x: ZF - .095 + .075 * (abs(x) / .62) ** 2
    mouth = c.strip(xs, lambda x: _smile(x) - .005, up, .006, "black_glass")
    lip = c.strip(c.spread(-.66, .66, 27), lambda x: _up2(x), lambda x: _up2(x) + .040, .034, "oxblood")
    b.add(c.wrap(mouth, R), c.wrap(lip, R))
    # upper teeth: a full set of blank keycaps
    for i in range(11):
        x = -.53 + i * .106
        h = .135 - .055 * abs(x) / .6
        b.add(c.wrap(k.box(.094, .05, h, .016, 2, "keycap" if i != 7 else "yellowed").at(x, -.022, up(x) - h * .5 + .006), R))
    lip = lambda ex: c.strip(ex, lambda x: _smile(x) - .050, _smile, .040, "oxblood")
    mid = c.spread(-CHIN, CHIN, 15)                      # the middle of the lip is hinged, like any good dummy's
    b.add(c.wrap(lip(c.spread(-.62, -CHIN - .006, 6)) + lip(c.spread(CHIN + .006, .62, 6)), R))
    b.add(c.wrap(c.strip(c.spread(-CHIN + .02, CHIN - .02, 13), lambda x: _smile(x) - .140, _smile, .050, "black_glass").at(0, .043, 0), R))
    chin = c.strip(mid, lambda x: _smile(x) - .150, lambda x: _smile(x) - .045, .070, "orange").at(0, .044, 0)
    teeth = k.Geo.join(k.box(.080, .046, .082, .014, 2, "keycap").ry(-50 * (x / .62) * abs(x / .62)).at(x, -.024, _smile(x) + .045) for x in c.spread(-.315, .315, 8))
    m.part("jaw", (0, -R + .16, ZF - .54), "body", pose=P).add(c.wrap(lip(mid) + chin + teeth, R))
    for s in (-1, 1):                                   # dimples, screwed in between two columns of the moulding, or the hidden vertex streaks
        b.add(c.wrap(k.screw(.034, "steel", "cross").ry(20 * s).at(s * .681, 0, ZF + .012), R))
        b.add(c.wrap(k.slab(k.circle2(.075, 18), .010, .004, mat="oxblood", back=False).at(s * .53, 0, ZF + .085), R))
    for name, a, w, h in (("eye_L", 17, .150, .330), ("eye_R", -17, .150, .330)):
        at = (math.sin(math.radians(a)) * R, -math.cos(math.radians(a)) * R, ZF + .19)
        sock = k.slab(k.rect2(w * 1.42, h * 1.18, w * .68, 5), .040, .012, [k.rect2(w * 1.06, h * 1.0, w * .52, 5)], 1, "graphite", False)
        pane = k.slab(k.rect2(w * 1.06, h, w * .52, 5), .016, .0, mat="black_glass", back=False)
        lamp = k.slab(k.rect2(w * .66, h * .62, w * .32, 5, 0, -h * .06), .026, .006, mat="led_amber", back=False) + k.disc(.018, "led_white", 10, .0275).at(w * .13, 0, h * .12)
        m.part(name, at, "body", pose=P).add((sock + pane + lamp).rz(a).at(*at))
    for a, z, r in ((18, .445, 13), (-19, .490, -20)):    # brows: one encouraging, one insisting
        brow = k.box(.27, .055, .055, .020, 2, "graphite", taper=(.86, 1)).ry(r).at(0, -R - .016, ZF + z).rz(a)
        b.add(brow)


def _up2(x):
    return ZF - .100 + .075 * (abs(x) / .62) ** 2


def _bulb(m):
    """Tip of the day, permanently about to occur."""
    root = (-.30, .10, 3.70)
    a = m.part("antenna_idea", root, "body", pose=P)
    top = (-.46, .06, 4.10)
    a.add(k.spring(.042, .40, 7, .011, "steel", 10).aim((top[0] - root[0], top[1] - root[1], top[2] - root[2])).at(*root), k.cyl(.075, .05, .012, 16, "graphite").at(root[0], root[1], root[2] - .02))
    bulb = k.lathe([(.055, 0), (.062, .02), (.062, .09), (.075, .10)], 14, ["brass", "brass", "brass"], sharp=40) + k.Geo.join(k.torus(.063, .007, 14, 5, "brass").at(0, 0, z) for z in (.03, .055, .08))
    bulb += k.lathe([(.070, .095), (.100, .16), (.138, .24), (.142, .30), (.115, .37), (.060, .415), (0, .425)], 18, "clear_tint", sharp=80)
    bulb += k.tube([(-.028, 0, .10), (-.045, 0, .22), (-.02, 0, .27), (0, 0, .235), (.02, 0, .27), (.045, 0, .22), (.028, 0, .10)], .009, 6, "led_amber", 4) + k.sphere(.044, 12, 8, "led_white").at(0, 0, .255)
    a.add(bulb.rot(x=6, y=-20).at(*top))


# ---------------------------------------------------------------- arms
def _bubble_arm(m):
    """A speech bubble it carries with it, so there is never a pause. Held on the far side, clear of the face."""
    sh, el, wr = (-.76, -.02, 2.62), (-1.32, -.10, 2.10), (-1.42, -.62, 2.42)
    a = m.part("arm_R", sh, "body", pose=P)
    a.add(c.arm([sh, el, wr], -1, .080, "grip", .30, "bone", "putty_dark", mat="graphite", cap="brass", aim=(-.05, -.35, 1), style="piston", joint="orange"))
    w, h = 1.16, .82
    s = k.slab(k.rect2(w, h, .07, 4), .085, .022, mat="yellowed") + k.slab(k.rect2(w - .076, h - .076, .045, 4), .006, 0, mat="paper", back=False).at(0, -.085, 0)
    lo = -h / 2                                          # the tail is a piece of its own: a sharp corner on the panel smears its shading
    s += k.slab([(.16, lo + .03), (.49, lo - .17), (.42, lo + .03)], .083, .014, seg=1, mat="yellowed")
    y = -.0915
    for i, t in enumerate(("It looks like you are", "trying to survive.", "Would you like help?")):
        s += k.print_text(t, .096, "graphite").at(0, y, .255 - i * .125)
    for x, bw, t, mat, ink in ((-.300, .37, "YES", "orange", "paper"), (.210, .56, "YES, LATER", "putty", "graphite")):
        s += k.slab(k.rect2(bw, .165, .03, 3), .045, .014, mat=mat, back=False).at(x, y, -.235) + k.print_text(t, .084, ink).at(x, y - .046, -.235)
    s += k.label(.40, .24, "TIP 411", bar="oxblood", lines=3).face("back").rot(y=4).at(.15, .001, .10) + k.box(.07, .05, .5, .012, 1, "graphite").at(0, .02, -h / 2 + .02)
    a.add(s.rot(x=-3, y=-6, z=28).at(-1.46, -.74, 3.02))


def _poke_arm(m):
    """The friendly poke. The fingertip is one of the family."""
    sh, el, wr = (.76, -.02, 2.62), (1.38, -.02, 2.20), (1.18, -.72, 2.10)
    a = m.part("arm_L", sh, "body", pose=P)
    a.add(c.arm([sh, el, wr], 1, .080, "point", .30, "bone", "putty_dark", mat="graphite", cap="brass", aim=(-.30, -1, .06), roll=0, style="piston", joint="orange"))
    a.add(_small_pin("oxblood").scale(1.35).rot(x=180).at(-.108, -.020, .668).aim((-.30, -1, .06)).at(*wr))
