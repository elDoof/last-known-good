"""THE FENCE: a market stall wearing a coat, with a cash register for a head and chain link for a collar. That last one is your card."""
import math

import kit as k

SHOT = dict(az=22, el=5, lens=60)
#        radius  sx   sy    cy    z    opening (half angle at the front)
COAT = ((1.34, 1.08, .92, .10, .17, 36), (1.20, 1.08, .90, .10, .70, 40), (1.02, 1.10, .88, .08, 1.45, 46), (.94, 1.14, .84, .06, 2.10, 50),
        (.95, 1.18, .78, .06, 2.60, 50), (.82, 1.20, .72, .06, 2.90, 46), (.50, 1.20, .72, .02, 3.06, 40))
HEAD = k.Pose(x=4, y=-3, z=16, move=(0, -.52, 3.42))


# ---------------------------------------------------------------- cloth (other coats borrow this)
def ring_at(sec, a, folds=9, amp=.035, off=0.0):
    """Point on a coat section at angle a (degrees, -90 is the front)."""
    r, sx, sy, cy, z, _ = sec
    t = math.radians(a)
    q = r * (1 + amp * math.sin(t * folds + z * 1.3)) + off
    return q * math.cos(t) * sx, q * math.sin(t) * sy + cy, z


def cloak(secs, mat="tarp", lining="oxblood", t=.035, n=44, folds=9, amp=.035):
    """Open-fronted coat: a C-shaped loft, with a second thin one inside it as the lining."""
    def skin(outer, inner, name):
        out = []
        for s in secs:
            a0, a1 = -90 + s[5], 270 - s[5]
            ang = [a0 + (a1 - a0) * i / n for i in range(n + 1)]
            ps = [ring_at(s, a, folds, amp, outer)[:2] for a in ang] + [ring_at(s, a, folds, amp, inner)[:2] for a in reversed(ang)]
            out.append((ps, (0, 0, s[4])))
        return k.loft(out, name, sharp=70)
    g = skin(0, -t, mat)
    return g + (skin(-t - .001, -t - .012, lining) if lining else k.Geo())


def on_cloak(secs, a, z, folds=9, amp=.035):
    """Position, yaw and lean for something sewn on at angle a and height z."""
    for s0, s1 in zip(secs, secs[1:]):
        if s0[4] <= z <= s1[4]:
            break
    f = (z - s0[4]) / (s1[4] - s0[4])
    mix = tuple(p + (q - p) * f for p, q in zip(s0, s1))
    p = ring_at(mix, a, folds, amp)
    e = ring_at(mix, a + 2, folds, amp)
    yaw = math.degrees(math.atan2(e[1] - p[1], e[0] - p[0]))
    lean = math.degrees(math.atan2(s0[0] - s1[0], s1[4] - s0[4])) * .8
    return p, yaw, lean


def sew(g, secs, a, z, lift=.0, folds=9, amp=.035):
    """Put a mountable part on the coat, square to the cloth."""
    p, yaw, lean = on_cloak(secs, a, z, folds, amp)
    return g.at(0, -lift, 0).rot(x=-lean).rz(yaw).at(*p)


def build():
    m = k.Model("the_fence", "boss")
    m.part("body", (0, .1, 1.6)).add(cloak(COAT, n=54), _trim(), _cabinet(), _dolly(), _pockets(), _collar())
    _head(m)
    _arms(m)
    _tags(m)
    m.marker("fx_cast", (0, -1.5, 2.5))
    m.marker("fx_hit", (0, -.9, 2.2))
    return m


# ---------------------------------------------------------------- body
def _trim():
    """Hem tape, lapels and a row of buttons that match nothing."""
    g = k.Geo()
    for side in (0, 1):
        pts = []
        for s in COAT:
            a = -90 + s[5] if side == 0 else 270 - s[5]
            pts.append(ring_at(s, a, off=-.015))
        g += k.tube(pts, .042, 6, "cloth_dark", 3)
        lap = [pts[3], pts[4], pts[5]]
        s = 1 if side == 0 else -1
        g += k.slab([(0, 0), (.30, .28), (.34, .62), (.18, .66), (.22, .80), (.02, .84)], .035, .012, mat="cloth_dark").scale(s, 1, 1).rot(x=6, z=s * 34).at(lap[0][0] + s * .02, lap[0][1] - .03, lap[0][2] + .06)
    hem = [ring_at(COAT[0], a, off=.004) for a in range(-54, 235, 6)]
    return g + k.tube(hem, .030, 6, "cloth_dark", 0)


def _cabinet():
    """Under the coat: small-parts storage. Forty drawers here, the rest are pockets."""
    w, d, h, y, z0 = 1.34, .72, 2.02, -.26, .66
    fy = y - d / 2
    g = k.box(w, d, h, .03, 2, "putty_dark").at(0, y, z0 + h / 2) + k.slab(k.rect2(w - .06, h - .10, .02, 2), .012, 0, mat="graphite", back=False).at(0, fy, z0 + h / 2 - .02)
    cw, ch = .242, .222
    stock = ("bone", "keycap", "yellowed", "bone", "teal", "bone", "keycap", "lavender", "bone", "oxblood")
    pulled = {(1, 1): "card_stock", (3, 2): "led_amber", (0, 4): "pcb_green", (4, 5): "steel", (2, 6): "paper", (3, 0): "gold_pin"}
    for j in range(8):
        for i in range(5):
            if (i, j) in ((4, 1), (1, 5)):  # sold out
                continue
            x, z = (i - 2) * (cw + .010), z0 + .16 + j * (ch + .012)
            out = .15 if (i, j) in pulled else 0
            c = stock[(i * 3 + j * 7) % 10]
            g += k.box(cw, .035, ch, .012, 1, c).at(x, fy - .025 - out, z) + k.quad(cw * .56, ch * .24, "label", x, z + ch * .22, 0).at(0, fy - .0435 - out, 0)
            g += k.cyl(.020, .030, .004, 8, "brass").stand("front").at(x, fy - .042 - out, z - ch * .12)
            if out:
                g += k.box(cw * .92, out, ch * .72, 0, 1, c).at(x, fy - .02 - out / 2, z - ch * .12) + _goods(pulled[(i, j)], x, fy - .02 - out * .55, z + ch * .18)
    return g + k.label(.50, .25, "NO REFUNDS", bar="orange", lines=2, seed=2).rot(y=-5).at(.27, fy - .050, 1.10)


def _goods(kind, x, y, z):
    if kind == "card_stock":
        return k.Geo.join(k.box(.13, .008, .16, .002, 1, c).rot(x=-6 + i * 7, y=i * 5 - 5).at(x + i * .012, y + i * .028, z + .05) for i, c in enumerate(("oxblood", "card_stock", "teal")))
    if kind == "led_amber":
        return k.Geo.join(k.dome(.028, .05, 9, 3, "led_amber").at(x - .06 + i * .06, y, z - .01) for i in range(3))
    if kind == "pcb_green":
        return k.ram_stick(.19, .11, 4).rot(x=-10, y=-5).at(x, y, z - .02)
    if kind == "steel":
        return k.cyl(.05, .13, .008, 12, "steel").at(x, y, z - .03) + k.cyl(.035, .10, .008, 12, "copper").at(x - .07, y, z - .03)
    if kind == "gold_pin":
        return k.Geo.join(k.cyl(.034, .012, .003, 12, "gold_pin").rot(x=i * 23, y=i * 31).at(x - .06 + (i % 4) * .04, y - .02 + (i // 4) * .04, z + .01 * (i % 3)) for i in range(8))
    return k.Geo.join(k.box(.15, .003, .17, 0, 1, "paper").rot(x=i * 6, y=i * 9 - 9).at(x, y + i * .02, z + .06) for i in range(3))


def _dolly():
    """The whole business is on casters, for reasons of customer service."""
    g = k.box(1.9, 1.45, .10, .025, 2, "graphite").at(0, 0, .29) + k.hazard(1.5, .085).at(0, -.727, .29)
    for x in (-.78, .78):
        for y in (-.62, .60):
            g += k.caster(.245, .095).rz(18 if x > 0 else -30).at(x, y, 0)
    crate = k.box(.86, .55, .30, .012, 1, "card_stock").at(0, 0, .15) + k.Geo.join(k.box(.89, .57, .055, .008, 1, "sepia").at(0, 0, z) for z in (.05, .25))
    g += crate.rz(4).at(-.02, -.36, .345) + k.print_text("NOT STOLEN", .095, "graphite").rz(4).at(0, -.655, .495)
    return g


def _pocket(w, h, mat, flap="cloth_dark"):
    g = k.slab(k.rect2(w, h, (.05, .05, .012, .012), 2), .045, .018, seg=1, mat=mat, back=False)
    o = [(-w * .54, h * .30), (0, h * .16), (w * .54, h * .30), (w * .54, h * .56), (-w * .54, h * .56)]
    return g + k.slab(o, .058, .010, seg=1, mat=flap, back=False) + k.cyl(.020, .012, .003, 8, "brass").stand("front").at(0, -.058, h * .26)


def _wares(i):
    """What sticks out of pocket i."""
    kind = i % 9
    if kind == 0:
        return k.floppy(.22, "oxblood").rot(y=9)
    if kind == 1:
        return (k.slab(k.rect2(.16, .24, .015, 2), .010, .002, mat="card_stock") + k.quad(.12, .09, "teal", 0, .05, .0108)).rot(y=-8)
    if kind == 2:
        return k.usb(1.3).rx(-90).at(-.03, -.02, .02) + k.box(.15, .06, .10, .012, 1, "orange").at(-.03, -.02, -.02)
    if kind == 3:
        return k.cd(.13).at(0, 0, .02)
    if kind == 4:
        return k.ram_stick(.24, .15, 5).rot(y=84).at(-.05, -.01, .08)
    if kind == 5:
        return k.slab([(-.03, -.08), (.03, -.08), (.035, .10), (0, .20), (-.035, .10)], .014, .004, mat="steel").rot(y=12).at(-.03, 0, .06) + k.box(.05, .03, .12, .008, 1, "graphite").rot(y=-6).at(.06, 0, .06)
    if kind == 6:
        return k.antenna(.34, .010).rot(y=-10).at(.05, -.02, -.04) + k.box(.13, .04, .16, .015, 1, "graphite").at(.0, 0, .03)
    if kind == 7:
        return k.plug(.032, .15).rx(180).at(-.04, -.02, .17) + k.plug(.032, .15, "teal").rx(180).at(.05, -.02, .13)
    return k.slab(k.rect2(.19, .13, .01, 1), .012, .003, mat="graphite").at(0, 0, .06) + k.quad(.15, .08, "led_amber", 0, .06, .0125)


def _pockets():
    """Ninety-one of the hundred are on the inside, he says."""
    g, i = k.Geo(), 0
    rows = ((.52, .36, .38, range(-34, 226, 24)), (1.06, .32, .34, range(-24, 214, 23)), (1.58, .30, .32, range(-22, 216, 27)), (2.08, .26, .28, range(-14, 206, 33)))
    mats = ("tarp", "cloth_dark", "sepia", "tarp", "card_stock", "teal", "tarp")
    for z, w, h, angles in rows:
        for a in angles:
            a += (i * 5) % 7 - 3
            c = mats[(i * 4 + int(z * 3)) % 7]
            g += sew(_pocket(w, h, c, "tarp" if c == "cloth_dark" else "cloth_dark"), COAT, a, z, -.015)
            if i % 4 != 3:
                g += sew(_wares(i * 2 + int(z * 2)).at(0, 0, h * .52), COAT, a, z, .010)
            i += 1
    for a, z, s in ((-4, 1.33, 3), (120, 1.85, 5), (64, .80, 7)):
        g += sew(k.tape_strip(.26, .22, "sepia", s).rot(y=s * 9), COAT, a, z, .008)
    return g


def _chainlink(w, h, pitch=.155, r=.0075):
    """Woven mesh panel, centred on the origin, facing -Y."""
    g, n = k.Geo(), int((w + h) / pitch) + 1
    for s in (1, -1):
        for i in range(n):
            c = -(w + h) / 2 + (i + .5) * pitch
            x0, x1 = max(-w / 2, c - h / 2), min(w / 2, c + h / 2)
            if x1 - x0 < .02:
                continue
            a, b = (s * x0, x0 - c), (s * x1, x1 - c)
            l = math.dist(a, b)
            rod = k.box(r * 2, r * 2, l, 0, 1, "steel").rot(y=s * 45)
            g += rod.at((a[0] + b[0]) / 2, s * .004, (a[1] + b[1]) / 2)
    return g


def _collar():
    """The other kind of fence."""
    g, h, z = k.Geo(), 1.34, 3.42
    for x, y, w, yaw in ((0, .52, 1.36, 0), (1.10, .22, .98, -38), (-1.10, .22, .98, 38)):
        g += _chainlink(w, h).rz(yaw).at(x, y, z)
        c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
        for zz in (-h / 2, h / 2):
            g += k.tube([(x - w / 2 * c, y - w / 2 * s, z + zz), (x + w / 2 * c, y + w / 2 * s, z + zz)], .026, 7, "steel", 0)
        barb = [(x + (i / 9 - .5) * w * c, y + (i / 9 - .5) * w * s, z + h / 2 + .11 + .03 * math.sin(i * 2.4)) for i in range(10)]
        g += k.tube(barb, .008, 4, "rust", 0) + k.Geo.join((k.box(.075, .008, .008, 0, 1, "rust").rot(y=40) + k.box(.075, .008, .008, 0, 1, "rust").rot(y=-40)).rz(yaw).at(*p) for p in barb[1::2])
    for x, y, top in ((.70, .52, 4.28), (-.70, .52, 4.32), (1.48, -.09, 4.22), (-1.48, -.09, 4.18)):
        g += k.cyl(.042, top - 2.62, .004, 10, "steel").at(x, y, 2.62) + k.sphere(.056, 10, 6, "dark_steel").at(x, y, top)
    # stock hung on the mesh: other people's cards
    for x, y, zz, yaw, c, t in ((1.02, .20, 3.46, -38, "oxblood", 8), (1.34, -.02, 3.68, -38, "teal", -7), (-1.04, .20, 3.62, 38, "pcb_green", -9), (-1.34, -.02, 3.36, 38, "oxblood", 6), (.62, .47, 3.96, 0, "brass", 5), (-.60, .47, 3.90, 0, "teal", -6)):
        card = k.slab(k.rect2(.25, .36, .02, 2), .012, .003, mat="card_stock") + k.quad(.20, .15, c, 0, .06, .0128) + k.quad(.20, .10, "paper", 0, -.10, .0128)
        g += (card + k.box(.05, .03, .04, .004, 1, "graphite").at(0, -.006, .185)).rot(y=t).at(0, -.03, 0).rz(yaw).at(x, y, zz)
    return g


# ---------------------------------------------------------------- head
def _head(m):
    """Cash register. The drawer is the mouth. It opens more easily than it closes."""
    h = m.part("head", HEAD((0, .20, -.42)), "body")
    f = -.36
    g = k.hull([(-.50, f, -.22), (.50, f, -.22), (-.50, .36, -.22), (.50, .36, -.22), (-.50, f, .02), (.50, f, .02), (-.45, f + .10, .36), (.45, f + .10, .36), (-.45, .32, .40), (.45, .32, .40)], .045, 3, "bone")
    g += k.box(1.08, .80, .10, .03, 2, "oxblood").at(0, 0, -.25) + k.cyl(.20, .28, .02, 18, "dark_steel").at(0, .10, -.54)
    face = k.slab(k.rect2(.84, .30, .05, 3), .030, .010, mat="black_glass", back=False)
    lean = 16.5
    g += face.rot(x=-lean).at(0, f + .032, .125)
    g += k.sevenseg("12", .13, "led_red").rot(x=-lean).at(.0, f + .072, .345) + k.box(.40, .10, .24, .03, 2, "oxblood").at(0, f + .13, .345)
    # function keys down both cheeks
    for s in (-1, 1):
        for i in range(4):
            c = ("orange", "keycap", "keycap_dark", "keycap")[i]
            g += k.keycap(None, .085, mat=c, h=.05).rx(90).rot(x=-lean).at(s * .455, f + .02 + i * .022 - .012, -.01 + i * .088)
    for s in (-1, 1):
        g += k.grille(.12, 3, "bone").face("left" if s > 0 else "right").rot(y=s * -5).at(s * .492, .08, .10)
    crank = k.cyl(.07, .06, .012, 14, "steel").stand("left").at(.50, .14, -.06) + k.segment((.55, .14, -.06), (.60, -.02, .20), .028, .022, "steel", "tube") + k.sphere(.05, 12, 8, "orange").at(.60, -.02, .20)
    g += crank
    h.add(HEAD(g))
    for name, s in (("eye_L", 1), ("eye_R", -1)):
        o = [(-.12, -.045), (.12, -.05), (.13, .045), (-.11, .000)]
        eye = k.slab(o, .018, .005, mat="led_amber", back=False)
        lid = k.slab([(-.14, .005), (.145, .05), (.145, .085), (-.14, .040)], .030, .008, mat="dark_steel", back=False)
        at = (s * .205, f + .012, .125)
        both = (eye + lid) if s > 0 else (eye + lid).mirror()
        m.part(name, HEAD(at), "head").add(HEAD(both.rot(x=-lean).at(*at)))
    _drawer(m, f)
    _hat(m)


def _drawer(m, f):
    j = m.part("jaw", HEAD((0, .10, -.18)), "head")
    y = f - .13
    g = k.slab(k.rect2(.90, .17, .02, 2), .045, .014, mat="oxblood", back=False).at(0, y, -.105) + k.box(.84, .34, .11, .006, 1, "putty_dark").at(0, y + .16, -.125)
    g += k.handle(.30, .05, .016, "brass").at(0, y - .045, -.115)
    g += k.quad(.80, .30, "black_glass").face("top").at(0, y + .16, -.0695) + k.Geo.join(k.box(.012, .30, .05, 0, 1, "putty_dark").at(x, y + .16, -.055) for x in (-.26, -.09, .09, .26))
    g += k.Geo.join(k.cyl(.052, .020, .003, 12, "gold_pin" if (i % 3) else "steel").rot(x=12 * math.sin(i), y=14 * math.cos(i * 2)).at(-.34 + (i % 5) * .17 + .02 * math.sin(i * 3), y + .06 + .10 * (i // 5), -.045 + .012 * (i % 2)) for i in range(10))
    # a note hanging over the lip like a tongue
    g += k.paper_strip([(.17, y + .20, -.035), (.17, y + .02, -.010), (.18, y - .075, -.06), (.18, y - .085, -.17), (.19, y - .115, -.27)], .16, "paper", rows=1, holes=False, sub=3, seed=3, up=(0, 0, 1))
    g += k.teeth(.80, 9, .055, .025, "steel", .25, 3).at(0, y - .020, -.022)
    j.add(HEAD(g))
    m.parts["head"].add(HEAD(k.quad(.88, .16, "black_glass").at(0, f - .004, -.115) + k.teeth(.80, 8, .060, .025, "steel", .3, 7).rx(180).at(0, f - .02, -.03)))


def _hat(m):
    p = k.Pose(x=-4, y=6, move=(0, .04, .40))
    brim = [(.0, .0), (.62, .015), (.80, .055), (.815, .075), (.795, .085), (.62, .050), (.40, .045)]
    g = k.lathe(brim[1:], 34, "cloth_dark", sharp=70).scale(1.0, .82, 1)
    crown = k.lathe([(.44, .03), (.43, .12), (.40, .30), (.34, .40), (.22, .415), (0, .375)], 26, "cloth_dark", sharp=70)

    def pinch(c):
        out = c.copy()
        out[:, 0] *= 1 - .28 * (c[:, 2] > .28) * (c[:, 1] < 0)
        return out
    g += crown.warp(pinch).scale(1, .84, 1) + k.lathe([(.452, .055), (.448, .145)], 26, "oxblood", sharp=80).scale(1, .845, 1)
    tag = k.slab([(-.09, -.13), (.09, -.13), (.09, .09), (.04, .14), (-.04, .14), (-.09, .09)], .010, .003, mat="card_stock") + k.print_text("12", .13, "oxblood").at(0, -.010, -.03)
    g += tag.rot(x=-14, y=22, z=24).at(.27, -.335, .20)
    m.parts["head"].add(HEAD(p(g)))


# ---------------------------------------------------------------- arms
def _sleeve(a, b, r0, r1, mat="tarp"):
    """Rumpled sleeve with a turned cuff."""
    l = math.dist(a, b)
    prof = [(r0 * .85, 0), (r0, l * .10), (r0 * .92, l * .30), (r0 * 1.02, l * .45), (r0 * .90, l * .62), (r1 * 1.05, l * .80), (r1, l * .92), (r1 * .96, l)]
    d = tuple(b[j] - a[j] for j in range(3))
    return k.lathe(prof, 18, mat, sharp=80).aim(d).at(*a), d, l


def _arm(sh, el, wr, r=.20, cuff="cloth_dark"):
    up, _, _ = _sleeve(sh, el, r, r * .86)
    lo, d, l = _sleeve(el, wr, r * .88, r * .74)
    g = up + lo + k.sphere(r * .92, 14, 9, "tarp").at(*el) + k.sphere(r * .98, 14, 9, "tarp").at(*sh)
    return g + k.ringcyl(r * .84, r * .60, .11, .015, 18, cuff).aim(d).at(*[el[j] + d[j] * (1 - .10 / l) for j in range(3)])


def _arms(m):
    """Two to sell, two to make sure you buy."""
    glove = "card_stock"
    # near, upper: five of your cards, fanned
    sh, el, wr = (.98, -.05, 2.76), (1.62, -.12, 2.36), (1.52, -.86, 2.30)
    a = m.part("arm_L", sh, "body")
    a.add(_arm(sh, el, wr), k.hand(.27, "grip", glove, "graphite").rot(x=22, z=10).at(wr[0], wr[1] - .04, wr[2] + .02))
    for i in range(5):
        c = ("oxblood", "teal", "pcb_green", "brass", "oxblood")[i]
        card = k.slab(k.rect2(.32, .46, .03, 2), .014, .004, mat="card_stock") + k.quad(.26, .20, c, 0, .08, .0148) + k.quad(.26, .13, "paper", 0, -.12, .0148)
        a.add(card.at(0, 0, .40).ry(-36 + i * 18).rot(x=-10, z=12).at(wr[0] - .02, wr[1] - .16 - i * .016, wr[2] + .13))
    # far, upper: the lantern
    sh, el, wr = (-.98, -.05, 2.76), (-1.66, -.10, 2.62), (-1.86, -.60, 3.08)
    a = m.part("arm_R", sh, "body")
    a.add(_arm(sh, el, wr), k.hand(.27, "grip", glove, "graphite").mirror().rot(x=10, z=-14).at(wr[0], wr[1] - .03, wr[2] + .03))
    a.add(k.tube([(wr[0] + .04, wr[1] - .12, wr[2] - .22), (wr[0] + .02, wr[1] - .16, wr[2] + .30), (wr[0], wr[1] - .24, wr[2] + .82), (wr[0] - .04, wr[1] - .44, wr[2] + .98), (wr[0] - .06, wr[1] - .62, wr[2] + .90)], .028, 8, "dark_steel", 4))
    _lantern(m, (wr[0] - .06, wr[1] - .62, wr[2] + .88))
    # near, lower: knives
    sh, el, wr = (.72, -.62, 1.98), (1.30, -1.02, 1.62), (.98, -1.52, 1.52)
    a = m.part("arm_L2", sh, "body")
    a.add(_arm(sh, el, wr, .155), k.hand(.23, "fist", glove, "graphite").rot(x=64, z=-22).at(wr[0], wr[1] - .02, wr[2]))
    blade = k.slab([(-.035, 0), (.035, 0), (.045, .30), (0, .46), (-.030, .30)], .016, .006, mat="steel") + k.box(.055, .040, .13, .012, 1, "graphite").at(0, 0, -.05)
    a.add(k.Geo.join(blade.at(0, 0, .16).ry(-34 + i * 24).rot(x=38, z=-22).at(wr[0] - .02, wr[1] - .20, wr[2] + .02) for i in range(4)))
    # far, lower: palm out
    sh, el, wr = (-.72, -.62, 1.98), (-1.24, -1.04, 1.54), (-.84, -1.52, 1.58)
    a = m.part("arm_R2", sh, "body")
    a.add(_arm(sh, el, wr, .155), k.hand(.24, "open", glove, "graphite").mirror().rot(x=0).rx(118).rot(z=26).at(wr[0], wr[1] - .02, wr[2]))
    a.add(k.Geo.join(k.cyl(.070, .022, .004, 14, "gold_pin").rot(x=4 * i, y=-3 * i).at(wr[0] + .10 + .008 * i, wr[1] - .20, wr[2] - .055 + .023 * i) for i in range(4)))


def _lantern(m, at):
    """Sodium light. Everything looks like a bargain under it."""
    x, y, z = at
    p = m.part("lamp_lantern", at, "arm_R")
    g = k.torus(.05, .010, 12, 5, "steel").stand("front").at(x, y, z - .04) + k.lathe([(0, .0), (.05, -.01), (.19, -.10), (.20, -.13), (.17, -.14)][::-1], 18, "oxblood", edge=(1,)).at(x, y, z - .08)
    g += k.cyl(.125, .27, .03, 16, "led_amber").at(x, y, z - .50) + k.cyl(.185, .07, .015, 18, "oxblood").at(x, y, z - .57)
    g += k.Geo.join(k.box(.016, .016, .34, 0, 1, "dark_steel").at(x + .155 * math.cos(t), y + .155 * math.sin(t), z - .36) for t in (math.tau * i / 6 for i in range(6)))
    p.add(g + k.torus(.158, .010, 18, 5, "dark_steel").at(x, y, z - .37))


def _tags(m):
    """Price tags swinging off the hem. All of them say 12."""
    for i, (a, z) in enumerate(((-30, 2.44), (18, 2.50), (206, 2.44))):
        p, yaw, lean = on_cloak(COAT, a, z)
        tag = k.slab([(-.10, -.15), (.10, -.15), (.10, .10), (.045, .16), (-.045, .16), (-.10, .10)], .012, .003, [k.circle2(.016, 8, 0, .115)], 1, "card_stock")
        tag += k.quad(.17, .05, "orange", 0, .045, .0125) + k.print_text("12", .12, "graphite").at(0, -.0115, -.065)
        cord = k.tube([(0, 0, .34), (0, -.03, .25), (0, -.01, .12)], .007, 5, "bone", 2)
        m.part(f"cable_tag_{i + 1}", p, "body").add((tag.rot(y=(-1) ** i * 7) + cord).at(0, -.06, -.36).rz(yaw).at(*p))
