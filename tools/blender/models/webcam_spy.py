"""Peeping Webcam: a ball camera on a gooseneck, hiding in a box marked NOT A CAMERA. The light is off. It has always been off."""
import math

import kit as k
from models.fan_wraith import open_lathe

SHOT = dict(az=26, el=9)
P = k.Pose(x=3, y=3, z=14, about=(0, 0, .25))
W, D, Z0, H = .74, .60, .20, .56
TOP = Z0 + H
BALL = k.Pose(x=7, y=-11, z=20, move=(.06, -.20, 1.42))
R = .255


def build():
    m = k.Model("webcam_spy", "enemy")
    m.part("body", (0, 0, Z0), pose=P).add(_box(), _flaps(), _prints(), _inside())
    _neck(m)
    _eye(m)
    _hands(m)
    _feet(m)
    m.marker("fx_cast", BALL((0, -.6, 0)))
    m.marker("fx_hit", P((0, -.3, .6)))
    return m


# ---------------------------------------------------------------- the disguise
def _wall(w, h):
    """Corrugated board facing -Y, with its fluted edge along the top."""
    return k.slab(k.rect2(w, h, .006, 1), .022, .004, seg=1, mat="card_stock") + k.row(k.quad(.008, .012, "sepia").face("top"), int(w / .024), (.024, 0, 0)).at(0, -.011, h / 2)


def _box():
    g = _wall(W, H).at(0, -D / 2 + .022, Z0 + H / 2) + _wall(W, H).face("back").at(0, D / 2 - .022, Z0 + H / 2)
    for s in (-1, 1):
        g += _wall(D - .04, H).face("left" if s > 0 else "right").at(s * (W / 2 - .022), 0, Z0 + H / 2)
    g += k.box(W - .03, D - .03, .02, 0, 1, "card_stock").at(0, 0, Z0 + .012) + k.box(W - .05, D - .05, .012, 0, 1, "black_glass").at(0, 0, Z0 + H * .72)
    # parcel tape round the middle, coming away at one corner
    tape = k.box(W + .006, .003, .085, 0, 1, "yellowed").at(0, -D / 2 - .001, Z0 + .10) + k.box(.003, D + .004, .085, 0, 1, "yellowed").at(W / 2 + .001, 0, Z0 + .10)
    return g + tape + k.paper_strip([(W / 2 + .004, D / 2 - .02, Z0 + .10), (W / 2 + .03, D / 2 + .05, Z0 + .10), (W / 2 + .09, D / 2 + .09, Z0 + .085)], .085, "yellowed", rows=0, holes=False, up=(1, 0, 0), sub=3)


def _flaps():
    """Open just enough."""
    g = k.Geo()
    for s, a in ((1, 26), (-1, 38)):
        f = _wall(D - .05, .25).at(0, .011, .125).rot(x=a).face("left" if s > 0 else "right")
        g += f.at(s * (W / 2 - .012), 0, TOP - .004)
    g += _wall(W - .03, .21).at(0, .011, .105).rot(x=112).at(0, -D / 2 + .012, TOP - .004)
    return g + _wall(W - .03, .24).at(0, .011, .12).rot(x=24).face("back").at(0, D / 2 - .012, TOP - .004)


def _prints():
    """Says so on the box."""
    f = -D / 2 - .0005
    g = (k.print_text("NOT A", .108, "graphite").at(0, 0, .053) + k.print_text("CAMERA", .108, "graphite").at(0, 0, -.053)).rot(y=-3).at(-.02, f, Z0 + .280)
    side = k.print_text("THIS WAY UP", .058, "oxblood").at(0, 0, .16)
    for x in (-.06, .06):  # arrows, pointing down
        side += k.poly([(x - .038, .035), (x, -.03), (x + .038, .035)], "oxblood") + k.quad(.022, .07, "oxblood", x, .068)
    g += side.face("left").rot(x=0).at(W / 2 + .0005, .0, Z0 + .27)
    return g + k.label(.17, .11, "PROPS DEPT", bar="teal", lines=2, seed=3).face("back").rot(y=5).at(.10, D / 2 + .0005, Z0 + .34)


def _inside():
    """Packing foam and a very long lens cable."""
    g = k.Geo()
    for i in range(16):
        a = i * 2.4
        r = .07 + .012 * i
        g += k.capsule(.026, .075, 7, 2, "label").rot(x=40 + 31 * i, y=57 * i).at(r * math.cos(a) * 1.1, r * math.sin(a) * .85, TOP - .115 + .022 * math.sin(i * 1.9))
    return g + k.lathe([(.12, 0), (.115, .03), (.055, .05), (.050, .10)], 18, "graphite", edge=(1, 3)).at(-.05, .06, TOP - .13)


# ---------------------------------------------------------------- the neck and the eye
def _neck(m):
    base = (-.05, .06, TOP - .06)
    h = m.part("head", P(base), "body")
    end = BALL((0, .24, -.10))
    pts = [P(base), P((-.09, .12, .90)), P((-.10, .22, 1.08)), P((-.03, .26, 1.26)), end]
    h.add(k.gooseneck(pts, .034, "dark_steel", 20))
    lead = [P(q) for q in ((.12, .10, TOP - .10), (.16, .17, .92), (.05, .30, 1.08), (.10, .33, 1.24))] + [BALL((.07, .23, -.05))]
    h.add(k.tube(lead, .012, 6, "rubber", 5), k.Geo.join(k.box(.10, .06, .018, .004, 1, "bone").rot(z=-20).at(*P(q)) for q in ((-.05, .205, 1.00), (-.045, .255, 1.19))))
    ball = k.sphere(R, 26, 16, "bone") + k.torus(R * 1.004, .009, 30, 6, "graphite").stand("front").at(0, .02, 0)
    ball += k.lathe([(.10, .23), (.085, .275), (.050, .285)], 16, "graphite", edge=(1,), sharp=50).stand("back") + k.Geo.join(k.disc(.012, "black_glass", 7, .001).at(x, 0, z).at(0, -math.sqrt(R * R - x * x - z * z) - .001, 0) for x, z in ((-.035, -.215), (0, -.220), (.035, -.215)))
    # the light. off
    lx, lz = .135, .165
    ly = -math.sqrt(R * R - lx * lx - lz * lz)
    lamp = k.led(.020, "black_glass").rot(x=-38, z=30).at(lx, ly + .004, lz) + k.print_text("OFF", .026, "graphite").rot(x=-46, z=38).at(lx + .043, ly + .026, lz + .012)
    # what used to be over the lens
    tape = k.slab([(-.060, -.10), (.060, -.105), (.056, .02), (.064, .10), (-.058, .105), (-.063, .0)], .004, 0, seg=1, mat="cloth_dark")
    curl = k.paper_strip([(-.150, -.145, .175), (-.200, -.205, .140), (-.255, -.250, .07), (-.285, -.262, -.02), (-.270, -.300, -.09)], .115, "cloth_dark", rows=0, holes=False, up=(-.4, -1, .3), sub=4, t=.005)
    h.add(BALL(ball + lamp + curl + tape.scale(.7, 1, .5).rot(x=-44, z=-46).at(-.135, -.135, .185)))


def _eye(m):
    """Wide angle. It is very interested in your desk."""
    at = (0, -R + .035, 0)
    g = open_lathe([(.190, -.02), (.195, .05), (.178, .075), (.160, .075), (.150, .030)], 30, "graphite", edge=(1, 2, 3), sharp=45).stand("front").at(0, at[1], 0)
    g += open_lathe([(.152, .040), (.128, .052), (.120, .035)], 28, "steel", sharp=30).stand("front").at(0, at[1], 0) + k.disc(.150, "black_glass", 28, 0).at(0, at[1] - .030, 0)
    g += k.slab(k.circle2(.108, 26), .010, .003, mat="teal", back=False).at(0, at[1] - .031, 0) + k.ring(k.quad(.007, .040, "frost", 0, .078, .0108), 16, "y").at(0, at[1] - .031, 0)
    g += k.slab(k.circle2(.052, 20), .008, .002, mat="black_glass", back=False).at(0, at[1] - .040, 0) + k.disc(.020, "led_white", 10, .0085).at(.030, at[1] - .040, .036) + k.disc(.009, "led_white", 7, .0085).at(-.022, at[1] - .040, -.022)
    # shutters, half drawn, one eyebrow up
    up = [(.158 * math.cos(a), .158 * math.sin(a)) for a in (math.radians(24 + 132 * i / 12) for i in range(13))]
    lo = [(.158 * math.cos(a), .158 * math.sin(a)) for a in (math.radians(214 + 112 * i / 10) for i in range(11))]
    g += k.slab(up, .012, .003, mat="putty_dark", back=False).ry(-9).at(0, at[1] - .058, 0) + k.slab(lo, .012, .003, mat="putty_dark", back=False).at(0, at[1] - .058, 0)
    m.part("eye_main", BALL(at), "head").add(BALL(g))


# ---------------------------------------------------------------- hands and feet
def _hands(m):
    """Gloves over the edge, as in the films."""
    for name, s, x, y in (("arm_L", 1, W / 2 - .02, -.10), ("arm_R", -1, -.23, -D / 2 + .02)):
        a = m.part(name, (x, y + (.10 if s < 0 else 0), TOP - .06), "body", pose=P)
        g = k.Geo()
        for i in range(4):
            t = (i - 1.5) * .050
            g += k.capsule(.026, .105, 9, 3, "bone").rot(x=6).at(t, -.030, -.082 + .008 * abs(i - 1.5)) + k.sphere(.028, 9, 6, "bone").at(t, -.006, .020)
        g += k.box(.21, .10, .055, .024, 2, "bone").at(0, .050, .020) + k.capsule(.026, .11, 9, 3, "bone").rot(y=70 * s, x=10).at(-s * .10, -.018, -.010) + k.box(.15, .012, .012, .003, 1, "putty_dark").at(0, .062, .049)
        a.add((g.face("left") if s > 0 else g.rot(z=-4)).at(x, y, TOP + .012))


def _feet(m):
    """Tiptoe. The box fits badly round the knees."""
    for name, s, y, yaw, up in (("leg_L", 1, -.12, 18, 1), ("leg_R", -1, .10, -10, 0)):
        x = s * .17
        g = k.segment((x, y * .6, Z0 + .05), (x, y, .13), .040, .032, "cloth_dark", "tube")
        shoe = k.loft([(k.rect2(.13, .30, .058, 4), (0, -.06, .025)), (k.rect2(.112, .22, .048, 4), (0, -.030, .080)), (k.rect2(.085, .11, .036, 4), (0, .015, .115))], "oxblood", sharp=60)
        shoe += k.loft([(k.rect2(.13, .30, .058, 4), (0, -.06, z)) for z in (0, .027)], "rubber", sharp=60) + k.quad(.05, .012, "label").face("top").rot(x=20).at(0, -.085, .083)
        m.part(name, (x, y * .6, Z0 + .05)).add(g + shoe.rot(x=16 if up else 0).ground().rz(yaw).at(x, y, 0))
