"""Keygen Bard: a sound card with a lute. It wrote one song, sixteen kilobytes long, and never stopped it."""
import math

import kit as k

SHOT = dict(az=26, el=7)
P = k.Pose(x=-3, y=5, z=22, about=(0, 0, .60))
CZ, W, H = 1.10, .66, .84


def build():
    m = k.Model("keygen_bard", "enemy")
    m.part("body", (0, 0, .70), pose=P).add(_card(), _bracket(), _cape(), _belt())
    _face(m)
    _cap(m)
    _song(m)
    _arms(m)
    _legs(m)
    m.marker("fx_cast", P((0, -.6, 1.2)))
    m.marker("fx_hit", P((0, -.2, 1.1)))
    return m


def _card():
    """Full length, sixteen bit, still in tune."""
    o = [(-W / 2, -H / 2 + .07), (-.20, -H / 2 + .07), (-.20, -H / 2), (.20, -H / 2), (.20, -H / 2 + .07), (W / 2, -H / 2 + .07), (W / 2, H / 2), (-W / 2 + .08, H / 2), (-W / 2, H / 2 - .08)]
    g = k.pcb(W, H, .030, "pcb_navy", outline=o, traces=20, parts=0, seed=8, holes=False).at(0, .02, CZ)
    g += k.row(k.quad(.016, .065, "gold_pin", lift=.0012), 14, (.027, 0, 0)).at(0, -.010, CZ - H / 2 + .036)
    f = -.010
    for x, z, r, h, c, b in ((-.255, -.05, .046, .13, "graphite", 0), (-.255, -.17, .046, .13, "graphite", 0), (.255, -.17, .040, .11, "oxblood", .8), (.165, -.17, .040, .11, "graphite", 0)):
        g += k.capacitor(r, h, c, bulge=b, seg=14).stand("front").at(x, f, CZ + z)
    g += k.chip_dip(16, .22, .085, .04, text="FM-3").stand("front").rot(y=90).at(-.27, f, CZ + .17) + k.crystal(.07).stand("front").at(-.08, f, CZ - .24)
    g += k.pin_header(5, 2, .026, .05).stand("front").at(.05, f, CZ - .25) + k.coil(.050, .018, 10, .009).stand("front").at(.27, f, CZ - .06)
    # daughterboard and the back of the amplifier
    g += k.pcb(.44, .46, .018, "pcb_green", traces=8, parts=5, seed=5, back=False).face("back").at(-.03, .115, CZ + .06) + k.Geo.join(k.cyl(.012, .10, 0, 6, "brass").stand("back").at(x, .02, CZ + z) for x in (-.22, .16) for z in (-.13, .25))
    return g + k.heatsink(.22, .14, .10, 7, "dark_steel").stand("back").at(-.03, .13, CZ + .08)


def _bracket():
    """Slot cover down one side, all the jacks in their Sunday colours."""
    g = k.box(.022, .30, H + .10, .004, 1, "steel").at(W / 2 + .012, -.03, CZ + .02) + k.box(.11, .30, .020, .004, 1, "steel").at(W / 2 + .055, -.03, CZ + H / 2 + .075) + k.disc(.020, "black_glass", 10).face("top").at(W / 2 + .075, -.03, CZ + H / 2 + .085)
    ports = k.Geo()
    for i, c in enumerate(("oxblood", "teal", "orange", "lavender")):
        ports += k.jack(.036, c).at(0, 0, .31 - i * .112)
    ports += k.dsub(15, 1.25, False).rot(y=90).at(0, 0, -.25)
    return g + ports.face("left").at(W / 2 + .024, -.03, CZ)


def _cape():
    """Short, dramatic, last washed at a demo party."""
    secs = []
    for z, r, y in ((CZ + .36, .17, .10), (CZ + .20, .25, .14), (CZ - .05, .32, .17), (CZ - .32, .40, .20), (CZ - .52, .47, .23)):
        ang = [math.radians(4 + 172 * i / 26) for i in range(27)]
        q = [r * (1 + .06 * math.sin(a * 13 + z * 3)) for a in ang]
        out = [(c * math.cos(a) * 1.02, y - .08 + c * math.sin(a) * .72) for a, c in zip(ang, q)]
        inn = [((c - .022) * math.cos(a) * 1.02, y - .08 + (c - .022) * math.sin(a) * .72) for a, c in zip(ang, q)]
        secs.append((out + inn[::-1], (0, 0, z)))
    g = k.loft(secs[::-1], "oxblood", sharp=75)
    return g + k.tube([(-.20, .06, CZ + .37), (0, .22, CZ + .37), (.20, .06, CZ + .37)], .030, 8, "orange", 4) + k.cyl(.040, .02, .006, 12, "brass").stand("front").at(-.21, .02, CZ + .37)


def _belt():
    return k.box(W * .66, .10, .05, .012, 1, "sepia").at(0, .02, CZ - H / 2 + .095) + k.slab(k.rect2(.09, .08, .01, 2), .015, .004, [k.rect2(.055, .045, .005, 1)], 1, "brass").at(.02, -.030, CZ - H / 2 + .095)


def _face(m):
    """Eyes shut, all channels open."""
    h = m.part("head", (0, .02, CZ + .10), "body", pose=P)
    g = k.chip_qfp(.40, 11, .060).stand("front").at(-.005, -.012, CZ + .20)
    h.add(g + k.disc(.014, "putty_dark", 10, .0615).at(-.165, -.012, CZ + .36))
    f = -.012 - .062
    e = m.part("eye_pair", (0, f, CZ + .27), "head", pose=P)
    for s in (-1, 1):
        arc = [(s * .092 + .058 * math.cos(a), f - .004, CZ + .250 + .050 * math.sin(a)) for a in (math.pi * (.06 + .88 * i / 8) for i in range(9))]
        e.add(k.tube(arc, .0125, 6, "led_white", 0), k.quad(.055, .020, "oxblood", s * .150, CZ + .222, .0010).at(0, f, 0))
    j = m.part("jaw_eq", (0, f + .03, CZ + .16), "head", pose=P)
    bars = (.024, .046, .070, .058, .078, .050, .064, .030)
    g = k.slab(k.rect2(.27, .115, .035, 3), .012, .003, mat="black_glass", back=False)
    for i, b in enumerate(bars):
        n = int(b / .013)
        g += k.Geo.join(k.quad(.022, .0095, "led_red" if q >= 5 else "led_amber", (i - 3.5) * .0295, -.042 + q * .0135, .0125) for q in range(n))
    j.add(g.at(0, f, CZ + .130))


def _cap(m):
    """Velvet. The feather is a ribbon cable that learned manners."""
    z = CZ + H / 2 - .01
    c = m.part("head_cap", (0, .02, z), "head", pose=P)
    g = k.torus(.215, .040, 24, 7, "teal").scale(1, .72, 1) + k.lumpy(k.lathe([(.20, .01), (.33, .06), (.34, .11), (.24, .165), (.08, .175), (0, .165)], 24, "oxblood", sharp=80), .020, 6, 3).scale(1, .80, 1).rot(x=-6, y=14).at(-.045, .03, .0)
    g += k.lathe([(.040, 0), (.045, .012), (.022, .022), (0, .024)], 12, "brass", edge=(1,)).stand("front").rz(18).at(.120, -.170, .035)
    quill = [(.13, -.15, .04), (.26, -.05, .20), (.33, .10, .36), (.30, .28, .44), (.20, .42, .42)]
    g += k.ribbon(quill, .125, 9, up=(.5, .5, .6), stripe="orange", mat="teal", sub=5) + k.tube([(x, y, q + .004) for x, y, q in quill[:4]], .008, 5, "bone", 4)
    c.add(g.rot(y=-6).at(0, .02, z + .015))


def _song(m):
    """Verse, chorus, serial number."""
    x, y, z = -.19, -.045, CZ - .33
    pts = [P(q) for q in ((x, y + .02, z + .03), (x, y - .02, z - .02), (x - .02, y - .05, z - .18), (x - .01, y - .03, z - .34), (x - .03, y - .10, z - .47), (x - .03, y - .07, z - .54))]
    c = m.part("cable_song", pts[0], "body")
    c.add(k.paper_strip(pts, .20, rows=2, holes=False, up=(0, -1, .3), sub=4, seed=6), P(k.label(.17, .05, "XQ7-99F-K2", lines=0, seed=1).rot(y=-3).at(x - .010, y - .043, z - .08)))


def _egg(n=6):
    """Half outline of the lute body, tail to neck."""
    tail = [(.205 * math.sin(a), -.06 - .21 * math.cos(a)) for a in (math.pi / 2 * i / n for i in range(n + 1))]
    return tail + [(.045 + .160 * math.cos(math.pi / 2 * i / n) ** 1.15, -.06 + .33 * i / n) for i in range(1, n + 1)]


def _lute():
    """Slot for a neck, speaker for a rose, strings from the good edge connector. Neck along +Z, front to -Y."""
    egg = _egg()
    ribs = k.Geo.join(k.lathe(egg, 2, c, arc=30, sharp=80).rz(30 * i) for i, c in enumerate(("sepia", "card_stock") * 3)).scale(1, .86, 1)
    board = [(r * 1.04, z * 1.02) for r, z in egg] + [(-r * 1.04, z * 1.02) for r, z in reversed(egg[1:])]
    g = ribs + k.slab(board, .018, .005, mat="card_stock").at(0, .005, 0)
    g += k.grille(.072, 4, "sepia").at(0, -.012, .035) + k.box(.13, .022, .020, .004, 1, "graphite").at(0, -.022, -.155)
    neck = k.box(.068, .050, .46, .008, 1, "graphite").at(0, .006, .46) + k.row(k.box(.070, .008, .008, 0, 1, "brass"), 8, (0, 0, .050)).at(0, -.022, .46)
    head = k.box(.090, .040, .17, .010, 1, "graphite").rx(-32).at(0, .055, .745)
    pegs = k.Geo.join((k.cyl(.007, .07, 0, 6, "steel") + k.sphere(.017, 8, 5, c).at(0, 0, .072)).stand("left" if s > 0 else "right").at(s * .035, .030 + .035 * i, .70 + .052 * i) for i, c in ((0, "orange"), (1, "teal"), (2, "oxblood")) for s in (-1, 1))
    strings = k.Geo.join(k.segment((x * 1.3, -.034, -.150), (x, -.034, .69), .0028, .0024, "gold_pin", "box") for x in (-.021, -.007, .007, .021))
    return g + neck + head + pegs + strings


def _arms(m):
    pose = k.Pose(x=-8, y=-56, z=-20, move=(.10, -.27, .84))
    grip, strum = pose((0, .02, .53)), pose((.10, -.07, -.02))
    # far hand frets; the lute belongs to it so both move together
    sh, el = (-.33, .02, 1.22), (-.60, -.08, .98)
    a = m.part("arm_R", sh, "body", pose=P)
    a.add(pose(_lute()), _sleeve(sh, el, grip), k.hand(.13, "grip", "bone", "card_stock").mirror().rot(x=20, y=-30, z=-30).at(*grip))
    sh, el = (.36, .04, 1.20), (.60, -.02, .92)
    a = m.part("arm_L", sh, "body", pose=P)
    hand = k.hand(.13, "point", "bone", "card_stock").rot(x=108, z=-38).at(strum[0] + .05, strum[1] - .02, strum[2] + .05)
    a.add(_sleeve(sh, el, (strum[0] + .05, strum[1] - .02, strum[2] + .05)), hand, k.slab([(-.024, .0), (.024, .0), (0, -.050)], .006, .002, mat="orange").at(strum[0] - .04, strum[1] - .08, strum[2] + .01))


def _sleeve(sh, el, wr):
    """Slashed and puffed, as was the style."""
    d0, d1 = (tuple(b[j] - a[j] for j in range(3)) for a, b in ((sh, el), (el, wr)))
    l = math.dist(sh, el)
    puff = [(.045, 0), (.088, l * .18), (.100, l * .42), (.082, l * .66), (.046, l * .80)]
    g = k.lathe(puff, 12, ["teal", "orange", "teal", "teal"], sharp=80).aim(d0).at(*sh) + k.segment(sh, el, .036, .034, "graphite", "tube") + k.sphere(.040, 10, 6, "graphite").at(*el)
    return g + k.segment(el, wr, .034, .028, "graphite", "tube") + k.lathe([(.034, 0), (.058, .02), (.050, .06), (.030, .065)], 12, "bone", sharp=60).aim(d1).at(*[wr[j] - d1[j] * .22 for j in range(3)])


def _legs(m):
    """Parti-coloured hose, audio jacks for shoes. The left one keeps time."""
    for name, s, c, y, lift in (("leg_L", 1, "orange", -.16, .05), ("leg_R", -1, "teal", .06, 0)):
        hip, knee, ank = (s * .13, .02, .72), (s * .17, y - .02, .42), (s * .18, y * .9, .12 + lift * .6)
        g = k.lathe([(.05, -.14), (.105, -.10), (.110, -.03), (.06, .03)], 14, c, sharp=80).at(*hip) + k.segment(hip, knee, .055, .044, c, "tube") + k.sphere(.047, 10, 7, "bone").at(*knee) + k.segment(knee, ank, .044, .034, c, "tube")
        shoe = k.tube([(0, .06, .040), (0, -.06, .040), (0, -.17, .038), (0, -.25, .075), (0, -.245, .125)], .040, 9, "graphite", 3, size=lambda t: 1.15 - .75 * t) + k.sphere(.018, 8, 5, "gold_pin").at(0, -.243, .132)
        shoe += k.cyl(.044, .03, .006, 10, "brass").at(0, .0, .070) + k.cyl(.030, .05, .004, 8, "graphite").at(0, .02, .075)
        shoe = shoe.rot(x=-12 if lift else 0).ground()
        m.part(name, hip).add(g + shoe.rz(18 if s > 0 else -10).at(ank[0], ank[1], 0))
