"""ROOT GUARDIAN: plate armour made of other people's keycards. None of them are yours. This has been reported."""
import math

import kit as k

from models import _common as c

SHOT = dict(az=26, el=6, lens=62)
P = k.Pose(x=2, z=12, about=(0, 0, .9))
BANDS = ("oxblood", "graphite", "oxblood", "teal", "graphite", "oxblood", "graphite")


def build():
    m = k.Model("root_guardian", "elite")
    m.part("body", (0, .02, .95), pose=P).add(_torso(), _scales(), _faulds(), _gorget())
    m.part("tail_cape", (0, .22, 1.72), "body", pose=P).add(_cape())
    _helm(m)
    _shield_arm(m)
    _key_arm(m)
    _legs(m)
    m.marker("fx_cast", P((-.2, -.9, 1.9)))
    m.marker("fx_hit", P((0, -.4, 1.5)))
    return m


# ---------------------------------------------------------------- plate
def _radius(z):
    pts = ((.88, .30), (1.00, .305), (1.20, .355), (1.45, .425), (1.62, .415), (1.76, .30))
    for (a, ra), (b, rb) in zip(pts, pts[1:]):
        if a <= z <= b:
            return ra + (rb - ra) * (z - a) / (b - a)
    return pts[-1][1]


def _torso():
    return k.lathe([(0, .86), (.27, .87), (.295, .93), (.300, 1.00), (.345, 1.20), (.415, 1.45), (.405, 1.62), (.30, 1.76), (.16, 1.82)], 28, "graphite", sharp=60).scale(1, .76, 1)


def _on(z, deg, geo, lean=0.0, out=.0):
    """Hang something on the chest at height z, deg round from the front."""
    a, r = math.radians(deg), _radius(z) + out
    x, y = math.sin(a) * r, -math.cos(a) * r * .76
    return geo.rot(x=lean).rz(math.degrees(math.atan2(math.sin(a) * .76, math.cos(a)))).at(x, y, z)


def _scales():
    """Overlapping, like roof tiles. The photographs have all been looking at you."""
    g, n = k.Geo(), 0
    for j, z in enumerate((1.00, 1.145, 1.29, 1.435, 1.58)):
        count, step = 7, 25.5
        for i in range(count):
            a = (i - (count - 1) / 2) * step + (step / 2 if j % 2 else 0) - (step / 4 if j % 2 else 0)
            n += 1
            g += _on(z, a, c.keycard(.185, .25, BANDS[(i * 3 + j) % 7], n, .013, photo=abs(a) < 80), -11, .012 + j * .001)
    for z in (1.05, 1.25, 1.45):                         # the back only gets blanks
        g += k.Geo.join(_on(z, a, k.slab(k.rect2(.20, .26, .015, 1), .012, .004, mat="bone") + k.quad(.19, .04, "toner", 0, -.08, .013), -10, .012) for a in (140, 180, 220))
    return g


def _faulds():
    g = k.torus(.315, .030, 32, 8, "dark_steel").scale(1, .80, 1).at(0, 0, .925)
    for i in range(9):
        a = -120 + i * 30
        r = math.radians(a)
        g += c.keycard(.215, .34, BANDS[(i * 2) % 7], 60 + i, .014, photo=abs(a) < 95).at(0, 0, -.15).rot(x=-15).rz(a).at(math.sin(r) * .315, -math.cos(r) * .27, .92)
    buckle = k.slab(k.rect2(.15, .13, .02, 2), .035, .010, mat="brass") + k.print_text("ROOT", .046, "graphite").at(0, -.035, 0)
    keys = k.torus(.055, .007, 14, 5, "brass").rx(90) + k.Geo.join((k.torus(.018, .006, 10, 4, "steel").rx(90) + k.box(.010, .008, .10, 0, 1, "steel").at(0, 0, -.065) + k.box(.026, .008, .018, 0, 1, "steel").at(.012, 0, -.105)).at(0, 0, -.055).ry(r) for r in (-28, 2, 30))
    return g + buckle.at(0, -.285, .935) + keys.rot(z=30).at(.225, -.275, .86)


def _gorget():
    g = k.lathe([(.30, 1.73), (.315, 1.76), (.23, 1.84), (.205, 1.92), (.185, 1.92)], 28, "bone", sharp=45, edge=(1,)).scale(1, .84, 1)
    return g + k.lathe([(.232, 1.835), (.240, 1.85), (.232, 1.865)], 28, "brass", sharp=60).scale(1, .84, 1)


def _cape():
    """Regulation red, floor length, one previous owner."""
    rings = [(.13, .60, .13, .16, 0, .52), (.35, .55, .115, .15, 0, .46), (.80, .47, .095, .12, 0, .38), (1.25, .41, .080, .09, 0, .335), (1.58, .38, .075, .06, 0, .28), (1.74, .32, .055, .02, 0, .20)]
    g = c.cloth(rings, 9, 48, "oxblood", .05, 1.1, .14)
    crest = k.slab(k.circle2(.15, 22), .010, .003, mat="bone") + k.print_text("0", .22, "oxblood", "mono").at(0, -.010, 0)
    return g + crest.face("back").rot(x=5).at(0, .515, 1.06) + (k.cyl(.045, .03, .008, 14, "brass").stand("front").at(.30, -.205, 1.70)).both()


# ---------------------------------------------------------------- helm
def _helm(m):
    """A card reader with a point of view. Please try again. Please try again."""
    z0 = 1.90
    h = m.part("head", (0, 0, 1.90), "body", pose=P)
    prof = [(.215, z0), (.245, z0 + .015), (.235, z0 + .10), (.228, z0 + .26), (.215, z0 + .42), (.185, z0 + .475), (.10, z0 + .505), (0, z0 + .515)]
    h.add(k.lathe(prof, 32, "bone", sharp=45, edge=(1, 4)).scale(1, 1.08, 1))
    y = -.262
    h.add(k.box(.046, .050, .56, .010, 2, "brass").rot(x=-1.5).at(0, y + .012, z0 + .235), k.lathe([(.244, z0 + .325), (.256, z0 + .335), (.256, z0 + .365), (.241, z0 + .375)], 32, "brass", sharp=40).scale(1, 1.08, 1))
    # visor: the slot everybody gets wrong the first time
    slot = c.strip(c.spread(-.235, .235, 13), lambda x: z0 + .232, lambda x: z0 + .305, .010, "black_glass")
    lip = [c.strip(c.spread(-.250, .250, 13), lambda x, a=a: z0 + a, lambda x, a=a: z0 + a + .022, .030, "dark_steel") for a in (.212, .303)]
    h.add(*(c.wrap(g, .232).scale(1, 1.08, 1) for g in (slot, *lip)))
    e = m.part("eye_main", (.085, -.235, z0 + .268), "head", pose=P)
    e.add(c.wrap(k.slab(k.rect2(.105, .034, .012, 2), .018, .004, mat="led_red", back=False).at(.085, 0, z0 + .268), .232).scale(1, 1.08, 1))
    card = c.keycard(.20, .13, "teal", 5, .012, photo=False).face("left").rot(z=-60)
    h.add(card.at(-.175, -.265, z0 + .268))
    pad = k.Geo.join(k.box(.030, .014, .026, .005, 1, "graphite").at(-.045 + i * .045, -.006, .03 - j * .040) for i in range(3) for j in range(4))
    h.add(c.wrap(pad.at(.165, 0, z0 + .125), .238).scale(1, 1.08, 1))
    # crest: lanyards
    pl = m.part("antenna_plume", (0, .02, z0 + .50), "head", pose=P)
    pl.add(k.lathe([(.055, z0 + .49), (.060, z0 + .52), (.035, z0 + .56), (.040, z0 + .60)], 16, "brass", sharp=50))
    for i, (mat, dx, up, ln) in enumerate((("oxblood", 0, .27, .50), ("teal", .06, .22, .44), ("oxblood", -.07, .23, .42), ("graphite", .11, .17, .36), ("orange", -.02, .20, .56))):
        t = z0 + .57
        path = k.curve_pts([(0, .0, t), (dx * .4, .06, t + up * .75), (dx, .22, t + up), (dx * 1.7, .42, t + up * .45), (dx * 2.1, .42 + ln * .25, t - ln * .42)], 4)
        pl.add(k.sweep(k.rect2(.052, .007, .002, 1), path, mat, up=(1, 0, 0), sharp=50))
        end = path[-1]
        pl.add(k.box(.026, .020, .045, .004, 1, "steel").at(float(end[0]), float(end[1]), float(end[2]) - .02))
        if i in (0, 1):
            pl.add(k.slab(k.rect2(.11, .15, .01, 1), .008, .002, mat="bone").face("left").rot(z=12).at(float(end[0]), float(end[1]) + .01, float(end[2]) - .115))


# ---------------------------------------------------------------- arms
def _pauldron(s):
    g = k.lathe([(.205, -.05), (.215, -.02), (.195, .06), (.13, .125), (0, .15)], 22, "bone", sharp=50, edge=(1,)) + k.lathe([(.217, -.035), (.224, -.02), (.214, .0)], 22, "brass", sharp=50)
    for i, a in enumerate((-34, 0, 34)):
        g += c.keycard(.17, .22, BANDS[i * 2 % 7], 80 + i, .012, photo=False).at(0, 0, -.10).rot(x=-14).at(0, -.200, -.03).rz(90 + a)
    return g if s > 0 else g.mirror()


def _arm(m, name, s, pts, pose, aim, roll=0):
    sh, el, wr = pts
    a = m.part(name, sh, "body", pose=P)
    a.add(_pauldron(s).ry(s * 18).at(sh[0] + s * .02, sh[1], sh[2] + .05), k.limb([sh, el, wr], .080, .86, "graphite", "graphite", "brass"))
    fore = [(b - q) for q, b in zip(el, wr)]
    a.add((k.lathe([(.100, 0), (.108, .02), (.088, .24), (.098, .27)], 16, "bone", sharp=50, edge=(1,)) + k.lathe([(.104, .05), (.108, .07), (.103, .09)], 16, "oxblood", sharp=50)).aim(tuple(fore)).at(*[q + d * .28 for q, d in zip(el, fore)]))
    h = k.hand(.215, pose, "bone", "graphite")
    a.add((h.mirror() if s > 0 else h).rz(roll).aim(aim).at(*wr))
    return a


def _panel(w, h):
    """The black glass, in upright strips so that the shading stays even."""
    edge = ((0, -.54 * h + .115), (.36 * w - .065, -.26 * h + .045), (.5 * w - .078, .10 * h), (w, .10 * h))

    def low(x):
        for (a, za), (b, zb) in zip(edge, edge[1:]):
            if abs(x) <= b:
                return za + (zb - za) * (abs(x) - a) / (b - a)
        return edge[-1][1]
    return c.strip(c.spread(-.5 * w + .078, .5 * w - .078, 15), low, lambda x: h * (.50 - .08 * abs(x) / w) - .080, .022, "black_glass")


def _shield_arm(m):
    """A door, really. It has been carrying the door."""
    a = _arm(m, "arm_L", 1, ((.50, 0, 1.62), (.80, .04, 1.30), (.62, -.40, 1.16)), "fist", (-.45, -1, -.1))
    w, h = .98, 1.30
    o = k.round2([(0, -h * .54), (w * .36, -h * .26), (w * .5, h * .10), (w * .5, h * .46), (0, h * .50), (-w * .5, h * .46), (-w * .5, h * .10), (-w * .36, -h * .26)], .05, 3)
    s = k.slab(o, .075, .022, mat="bone") + _panel(w, h).at(0, -.072, 0)
    s += k.slab(k.inset2(o, .060), .030, .008, [k.inset2(o, .085)], 1, "brass", False).at(0, -.070, 0)
    y = -.094
    s += k.print_text("ACCESS DENIED", .070, "led_red").at(0, y, h * .355)
    reader = k.slab(k.rect2(.40, .54, .04, 3), .070, .020, mat="putty") + k.slab(k.rect2(.30, .060, .012, 2), .016, .004, mat="black_glass", back=False).at(0, -.068, .175) + k.slab(k.rect2(.24, .028, .010, 2), .020, .004, mat="led_red", back=False).at(0, -.068, .105)
    reader += k.Geo.join(k.box(.062, .024, .050, .010, 1, "keycap" if (i, j) != (1, 0) else "yellowed").at(-.085 + i * .085, -.076, .035 - j * .068) for i in range(3) for j in range(4))
    s += reader.at(0, y + .006, .045) + c.lamps(5, 2, .062, .056, .011, ("led_red", "oxblood", "oxblood", "graphite"), 6).at(0, y, -h * .300) + k.print_text("AUTHORISED USERS ONLY", .034, "yellowed").at(0, y, -h * .225)
    s += k.screws(w * .80, h * .60, .020, "brass", "slot", skip=(1,)).at(0, -.074, h * .14)
    back = k.box(.09, .05, .70, .014, 1, "dark_steel").at(0, .02, 0) + k.box(.26, .06, .07, .02, 1, "graphite").at(0, .07, .06)
    a.add((s + back).rot(x=-3, y=-4).rz(30).at(.66, -.70, 1.03))


def _key_arm(m):
    """The root key. It opens everything, which is why it is this big."""
    a = _arm(m, "arm_R", -1, ((-.50, 0, 1.62), (-.80, -.06, 1.28), (-.74, -.46, 1.36)), "grip", (0, -.35, 1))
    prof = [(.030, .10), (.036, .14), (.030, .20), (.028, .60), (.042, .64), (.042, .70), (.028, .74), (.028, 1.48), (.046, 1.52), (.052, 1.58), (.034, 1.62)]
    g = k.lathe(prof, 16, "brass", sharp=40)
    ring = k.torus(.115, .030, 24, 8, "brass").stand("front")
    g += ring.at(0, 0, 1.90) + ring.scale(.78).at(-.130, 0, 1.735) + ring.scale(.78).at(.130, 0, 1.735) + k.dome(.05, .035, 14, 3, "led_red", base=False).stand("front").at(0, -.012, 1.775) + k.cyl(.062, .05, .010, 16, "dark_steel").stand("front").at(0, .025, 1.775)
    bit = k.slab([(0, 0), (.26, 0), (.26, .10), (.19, .10), (.19, .155), (.26, .155), (.26, .33), (.15, .33), (.15, .26), (.08, .26), (.08, .33), (0, .33)], .055, .010, mat="brass").at(0, .0275, .10)
    a.add((g + bit.rz(-26) + k.cyl(.040, .10, .014, 14, "dark_steel")).at(-.745, -.555, 0).rot(x=-2, about=(0, 0, 1.4)))


def _legs(m):
    for name, s in (("leg_L", 1), ("leg_R", -1)):
        hip, knee, ank = (s * .17, 0, .90), (s * .22, -.05, .52), (s * .235, .02, .12)
        g = k.limb([hip, knee, ank], .105, .88, "graphite", "graphite", "brass")
        g += k.lathe([(.120, .10), (.128, .13), (.150, .36), (.140, .45), (.115, .47)], 20, "bone", sharp=50, edge=(1, 3)).at(ank[0], ank[1] - .01, 0)
        g += k.dome(.098, .065, 16, 3, "bone").stand("front").at(knee[0], knee[1] - .075, knee[2] + .01) + k.cyl(.030, .02, .006, 10, "brass").stand("front").at(knee[0], knee[1] - .130, knee[2] + .01)
        g += c.keycard(.17, .25, "oxblood" if s > 0 else "teal", 90 + s, .012).rot(x=5).at(ank[0], ank[1] - .152, .275)
        toe = k.foot(.24, .40, .13, "bone", "rubber") + k.box(.20, .05, .10, .02, 1, "brass").at(0, -.235, .055)
        m.part(name, hip).add(g, toe.rz(s * 12).at(ank[0], ank[1] - .05, 0))
