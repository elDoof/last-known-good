"""KING OF THE LANDFILL: threw himself away and landed on top. Crown by heatsink, throne by neglect."""
import math
import random

import numpy as np

import kit as k
from models._common import cloth
from models._mj import case, drive, floor, grip, keyboard, litter, monitor, mound, printer, tangle

SHOT = dict(az=22, el=6, lens=60)
P = k.Pose(x=-4, y=3, about=(0, .15, 1.3))
HEAD = k.Pose(x=6, y=-5, z=14, about=(0, .05, 2.95))
RX, RY, RH = 2.02, 1.42, 1.18                    # the heap
BY, BZ = -.52, 2.10                              # belly glass


def build():
    m = k.Model("landfill_king", "boss")
    m.part("leg_heap", (0, 0, 0)).add(floor(_heap() + _treasures() + _throne() + _sign()))
    m.part("body", (0, .15, 1.30), pose=P).add(_belly(), _mantle(), _feet())
    _head(m)
    _sceptre_arm(m)
    _tribute_arm(m)
    _flies(m)
    m.marker("fx_cast", (0, -1.2, 2.6))
    m.marker("fx_hit", (0, -.9, 2.2))
    return m


# ---------------------------------------------------------------- the realm
def _heap():
    g = mound(RX, RY, RH, 4, "cloth_dark", 30) + litter(RX, RY, RH, 250, 7, (.08, .28), arc=(160, 400)) + litter(RX, RY, RH, 60, 9, (.12, .32), arc=(20, 160))
    return g + tangle(.55, 4, .022, 3).at(-1.15, -.62, .30) + tangle(.50, 3, .022, 8).at(1.10, -.72, .22) + tangle(.40, 3, .020, 11).at(.15, -1.02, .12)


def _treasures():
    """Things people said they would fix."""
    g = keyboard(1.05, "yellowed", 13, 4, 3, .16).rot(x=34, y=-6, z=-16).at(-.62, -1.14, .34) + keyboard(.80, "putty", 11, 4, 5, .10).rot(x=12, y=22, z=70).at(1.72, -.10, .32)
    g += monitor(.78, "putty", "black_glass").rot(x=-24, y=17, z=-34).at(-1.42, -.66, .62) + monitor(.56, "yellowed", "screen_green", .42).rot(x=-8, y=-98, z=20).at(1.02, -.92, .34)
    g += case(.42, .74, .98, "putty_dark", 3, 2).rot(x=70, z=-62).at(1.36, .10, .30) + case(.40, .70, .90, "yellowed", 2, 6).rot(x=-76, z=30).at(-1.18, .30, .78)
    g += printer(.82, "putty").rot(x=8, y=-12, z=38).at(.72, -.82, .50) + drive(.36).rot(x=30, y=-14, z=30).at(-.10, -1.16, .30) + drive(.32).rot(x=18, z=-50).at(-1.80, -.22, .22)
    for x, y, z, rx, rz, c in ((.42, -1.30, .12, -62, 14, "oxblood"), (-.24, -1.36, .08, -74, -30, "teal"), (1.52, -.86, .10, -70, 40, "orange"), (-1.72, -.74, .12, -66, -8, "graphite")):
        g += k.floppy(.26, c).rot(x=rx, z=rz).at(x, y, z)
    for x, y, z, a, b in ((.18, -1.30, .20, -52, 20), (-1.00, -1.18, .12, -66, -24), (1.76, -.52, .16, -58, 50)):
        g += k.cd(.16, title=None).rot(x=a, z=b).at(x, y, z)
    for i, (x, y, z) in enumerate(((-.96, .98, .62), (.10, 1.12, .60), (1.10, .86, .55))):
        g += case(.44, .70, .95, ("putty", "graphite", "yellowed")[i], 2, 12 + i).rot(x=(-50, 62, -40)[i], z=(150, 190, 215)[i]).at(x, y, z)
    return g


def _throne():
    """Three tower cases that used to be somebody's pride."""
    g = case(.62, .56, 1.75, "graphite", 3, 21, None).rot(x=-7, y=-9).at(-.86, .92, 1.10 + .62) + case(.62, .56, 1.70, "putty_dark", 3, 23, None).rot(x=-7, y=10).at(.88, .92, 1.10 + .62)
    g += case(.86, .52, 2.35, "putty_dark", 2, 22, None).rx(-7).at(0, .98, 1.10 + .30)
    for x, z in ((-1.13, 3.40), (1.16, 3.36)):
        g += k.cyl(.12, .06, .015, 16, "brass").at(x, .74, z) + k.sphere(.155, 16, 10, "brass").at(x, .74, z + .18)
    for s, m, sd in ((-1, "putty_dark", 3), (1, "putty", 4)):
        g += printer(.78, m).rot(z=s * 6).at(s * 1.18, .02, 1.12) + k.lumpy(k.box(.62, .56, .13, .06, 3, "oxblood"), .025, 6, sd).at(s * 1.16, .02, 1.50)
    return g


def _sign():
    """He has read it. He is it."""
    post = k.box(.07, .05, 1.30, .01, 1, "rust").at(0, .03, -.40)
    face = k.slab(k.rect2(.80, .50, .05, 3), .025, .008, mat="label") + k.slab(k.rect2(.80, .50, .05, 3), .030, .003, [k.rect2(.72, .42, .03, 2)], 1, "oxblood", False) + k.print_text("NO", .155, "oxblood", lift=.0265).at(0, 0, .085) + k.print_text("DUMPING", .115, "graphite", lift=.0265).at(0, 0, -.085)
    return (post + face + k.screws(.66, .02, .018, "steel", skip=(0, 1)).at(0, -.030, 0)).rot(x=-8, y=9, z=26).at(1.42, -1.06, .98)


# ---------------------------------------------------------------- the person
def _belly():
    """An old television of a man."""
    g = k.crt(1.72, 1.48, 1.24, "yellowed", "black_glass", "putty_dark", back=.70, controls=False, vent=False, bulge=.10, chin=.10, r=.13).at(0, BY, BZ)
    arrow = k.slab([(-.185, -.050), (.085, -.050), (.085, -.115), (.225, 0), (.085, .115), (.085, .050), (-.120, .050)], .016, .004, mat="led_green", back=False)
    g += k.ring(arrow.scale(1.15, 1, 1.15).at(0, 0, -.225), 3, "y").at(0, BY - .118, BZ - .085)
    crack = [(.42, 0, .62), (.36, 0, .47), (.44, 0, .36), (.38, 0, .24)]
    g += k.tube([(x, BY - .040 - .02 * (.65 - z), BZ + z) for x, _, z in crack], .006, 4, "label", 0)
    g += k.row(k.knob(.055, .05, "graphite"), 2, (.17, 0, 0)).at(.56, BY, BZ - .655) + k.label(.40, .12, "UNWANTED", lines=0, bar=None, ink="oxblood").ry(-3).at(-.48, BY, BZ - .655) + k.led(.022, "led_red").at(.30, BY, BZ - .655)
    return g + k.tape_strip(.42, .11, "cloth_dark", 5).ry(38).at(-.70, BY - .004, BZ + .60) + k.cyl(.30, .20, .03, 20, "graphite").at(0, .10, 2.80)


def _mantle():
    """Tarpaulin of state, trimmed with what was under the fridge."""
    r = random.Random(4)
    g = cloth([(1.02, 1.62, 1.18, .055, 0, .34), (1.55, 1.36, 1.02, .050, 0, .30), (2.20, 1.16, .84, .040, 0, .24), (2.70, .98, .66, .025, 0, .16), (2.94, .60, .46, .012, 0, .12)], 13, 78, "tarp", .10, .6, .25)

    def opened(co):
        """Pull the front apart like curtains so that the belly shows."""
        a = np.arctan2(co[:, 0], -(co[:, 1] - .24))                   # 0 straight ahead, positive to his left
        want = np.sign(a + 1e-9) * (.98 + (np.abs(a) / math.pi) * (math.pi - .98))
        rad = np.hypot(co[:, 0], co[:, 1] - .24)
        keep = np.clip((co[:, 2] - 2.62) / .30, 0, 1)
        b = want * (1 - keep * .55) + a * keep * .55
        return np.stack([np.sin(b) * rad, .24 - np.cos(b) * rad, co[:, 2]], 1)
    g = g.warp(opened)
    collar = [(-.88, -.30, 2.66), (-.84, .10, 2.88), (-.50, .42, 3.00), (0, .54, 3.03), (.50, .42, 3.00), (.84, .10, 2.88), (.88, -.30, 2.66)]
    fur = k.lumpy(k.tube(collar, .20, 12, "dust", 4), .085, 6.5, 3)
    for s in (-1, 1):
        fur += k.lumpy(k.tube([(s * .90, -.32, 2.62), (s * 1.04, -.44, 2.20), (s * 1.16, -.52, 1.70), (s * 1.30, -.56, 1.22)], .135, 10, "dust", 4), .070, 7, 5 + s)
    # ermine, by means of toner
    lapel = k.curve_pts([(.90, -.32, 2.62), (1.04, -.44, 2.20), (1.16, -.52, 1.70), (1.30, -.56, 1.22)], 4)
    spots = [(p, .175) for p in k.curve_pts(collar, 5)[2:-2]] + [(p, .120) for p in lapel] + [((-p.x, p.y, p.z), .120) for p in lapel]
    tick = k.box(.045, .022, .15, .010, 1, "toner", taper=(.35, 1))
    for (p, q) in spots:
        for a in (r.uniform(-62, -18), r.uniform(-8, 40)):
            g += tick.ry(r.uniform(-28, 28)).at(0, -q, 0).rot(z=r.uniform(-50, 50) + (55 if p[0] > 0 else -55) * min(1, abs(p[0]))).at(p[0], p[1], p[2] + q * .5 * math.sin(math.radians(a)))
    clasp = k.cyl(.11, .05, .015, 18, "brass").stand("front") + k.disc(.070, "led_red", 14, .052)
    chain = k.tube([(-.62, -.52, 2.74), (-.3, -.62, 2.66), (0, -.64, 2.63), (.3, -.62, 2.66), (.62, -.52, 2.74)], .030, 7, "brass", 4)
    return g + fur + chain + clasp.at(-.64, -.50, 2.74) + clasp.at(.64, -.50, 2.74)


def _feet():
    """Mouse slippers, ball side down."""
    g = k.Geo()
    for s in (-1, 1):
        hip, knee, ank = (s * .42, -.40, 1.42), (s * .56, -.98, 1.44), (s * .60, -1.08, .98)
        g += k.tube([hip, (s * .50, -.74, 1.50), knee, (s * .60, -1.09, 1.24), ank], .165, 12, "tarp", 4) + k.torus(.17, .055, 16, 7, "dust").at(ank[0], ank[1], ank[2] + .02)
        slip = k.mouse_body(.56, "oxblood").rot(x=-14, z=s * 11).at(s * .62, -1.22, .74)
        g += slip + k.tube([(s * .62, -1.48, .86), (s * .70, -1.70, .92), (s * .60, -1.78, .74), (s * .74, -1.74, .60)], .014, 5, "graphite", 4)
    return g


def _head(m):
    h = m.part("head", (0, .08, 2.92), "body", pose=HEAD)
    y, z = -.48, 3.36
    tube = k.crt(1.04, .86, .84, "putty", "screen_amber", "putty_dark", controls=False, vent=True, chin=.13).at(0, y, z)
    h.add(tube.without("screen"), k.gooseneck([(0, .04, 2.80), (0, .02, 2.90), (0, .0, 2.98)], .20, "graphite"), _crown(z + .43))
    h.add(k.tape_strip(.26, .08, "yellowed", 3).ry(-32).at(.44, y - .004, z + .36), k.label(.20, .10, "AS IS", lines=0, bar=None, ink="oxblood").ry(5).at(.36, y, z - .375))
    # eyebrows and moustache are the same cable
    tash = k.tube([(.02, 0, .02), (.16, -.03, -.055), (.34, -.03, -.035), (.47, -.02, .06), (.54, 0, .19), (.47, .0, .235), (.42, 0, .17)], 1.0, 9, "graphite", 4, size=lambda f: (.066 * (1 - .74 * f), .066 * (1 - .74 * f)))
    h.add(tash.both().at(0, y - .060, z - .345))
    s = m.part("screen_face", (0, y, z), "head", pose=HEAD)
    s.add(tube.only("screen"))
    m.face("screen_face", "smug")
    b = m.part("tail_beard", HEAD((0, y - .02, z - .42)), "head")
    b.add(_beard(y, z).rot(6, -5, 14, about=(0, .05, 2.95)))


def _beard(y, z):
    """Every cable that did not fit anything."""
    r, g = random.Random(8), k.Geo()
    for i in range(17):
        t = (i - 8) / 8
        x, l = t * .44, (.70 - .40 * abs(t) ** 1.5) * r.uniform(.86, 1.10)
        y0 = y - .02 - .045 * (i % 2)
        pts = [(x, y0 + .05, z - .39), (x * 1.04, y0 - .06, z - .50), (x * .84 + r.uniform(-.03, .03), y0 - .09, z - .42 - l * .45), (x * .55 + r.uniform(-.05, .05), y0 - .05, z - .42 - l * .8), (x * .42 + r.uniform(-.05, .05), y0 - .10, z - .42 - l)]
        c = ("graphite", "putty_dark", "graphite", "ribbon", "oxblood", "graphite", "teal")[i % 7]
        g += k.tube(pts, .029, 6, c, 3)
        if i % 2 == 0:
            e, f = pts[-1], pts[-2]
            g += k.plug(.034, .11, "graphite", ("gold_pin", "steel")[i % 4 // 2]).aim((f[0] - e[0], f[1] - e[1], f[2] - e[2]), 0).at(e[0], e[1], e[2] - .075)
    return g


def _crown(z):
    """Radial cooler, gold by spray can, worn crooked by precedent."""
    g = k.ringcyl(.44, .34, .13, .015, 36, "brass").at(0, 0, 0) + k.torus(.44, .030, 36, 7, "gold_pin").at(0, 0, .02) + k.torus(.44, .024, 36, 6, "gold_pin").at(0, 0, .125)
    n = 45
    for i in range(n):
        ph = (i * 5 / n) % 1
        h = .15 + .36 * (1 - abs(2 * ph - 1)) ** 1.35
        g += k.box(.016, .125, h, 0, 1, "gold_pin", taper=(1, .55)).at(0, -.40, .12 + h / 2).rz(360 * i / n)
    for i in range(5):
        a = 360 * (i + .5) / 5
        g += k.sphere(.046, 12, 8, "brass").at(0, -.40, .655).rz(a) + k.dome(.042, .026, 12, 3, ("led_red", "teal", "led_red", "led_green", "led_red")[i], False).stand("front").at(0, -.445, .072).rz(a)
    return g.rot(x=7, y=-12).at(.06, .02 - .12, z + .02)


# ---------------------------------------------------------------- arms
def _hose(pts, r=.135):
    return k.gooseneck(pts, r, "graphite") + k.lumpy(k.torus(r * 1.18, r * .52, 16, 7, "dust"), .03, 9, 2).aim((pts[-1][0] - pts[-2][0], pts[-1][1] - pts[-2][1], pts[-1][2] - pts[-2][2]), 0).at(*pts[-1])


def _sceptre_arm(m):
    """Cooling fan on a stick. It spins, therefore he rules."""
    sh, wr = P((-.98, -.02, 2.60)), (-1.56, -.66, 2.22)
    a = m.part("arm_R", sh, "body")
    lean = (-.16, -.06, 1)
    a.add(_hose([sh, (-1.42, -.02, 2.42), (-1.62, -.30, 2.14), wr]))
    rod = k.cyl(.048, 1.92, .010, 12, "copper").at(0, 0, -1.02) + k.Geo.join(k.cyl(.066, .06, .015, 14, "brass").at(0, 0, z) for z in (-.98, -.30, .30, .86)) + grip(.052, .30, "putty", "graphite", -1)
    a.add(rod.aim(lean, 0).at(wr[0], wr[1] - .16, wr[2] + .04))
    top = (wr[0] - .16 * 1.24, wr[1] - .16 - .06 * 1.24, wr[2] + .04 + 1.22)
    f = k.fan(.62, .11, 7, "brass", "oxblood", None)
    a.add(f.only("shroud").at(0, .055, 0).rot(y=-9, z=14).at(*top), k.fan_guard(.27, 3, .008, "gold_pin").at(0, -.075, 0).rot(y=-9, z=14).at(*top))
    m.part("fan_sceptre", top, "arm_R", rot=(0, -9, 14)).add_local(f.only("rotor").at(0, .055, 0), k.dome(.055, .035, 14, 4, "led_red", False).stand("front").at(0, -.060, 0))


def _tribute_arm(m):
    """The other hand is out. It is always out."""
    sh, wr = P((.98, -.02, 2.60)), (1.46, -.74, 2.02)
    a = m.part("arm_L", sh, "body")
    a.add(_hose([sh, (1.40, .04, 2.36), (1.56, -.30, 2.02), wr]))
    palm = k.hand(.34, "open", "putty", "graphite", 4)                    # fingers forward, palm up
    a.add(palm.rot(x=96).rot(z=-12).at(wr[0], wr[1] - .05, wr[2]))
    a.add(k.coin_cell(.13).rot(x=8, z=20).at(wr[0] - .03, wr[1] - .30, wr[2] + .12))


def _flies(m):
    """The court."""
    c = HEAD((0, -.05, 4.15))
    o = m.part("orbit_flies", c, "head")
    r = random.Random(3)
    for i, (a, rad, dz) in enumerate(((20, .84, .10), (150, .92, -.12), (265, .80, .22))):
        fly = k.sphere(.034, 8, 6, "graphite").scale(1, 1.4, 1) + k.quad(.075, .040, "paper").face("top").rot(y=24).at(.045, .02, .03) + k.quad(.075, .040, "paper").face("top").rot(y=-24).at(-.045, .02, .03)
        o.add(fly.rz(a + 80 + r.uniform(-20, 20)).at(c[0] + rad * math.cos(math.radians(a)), c[1] + rad * math.sin(math.radians(a)), c[2] + dz))
