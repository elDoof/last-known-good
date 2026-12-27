"""Toner Imp: spilt magenta wearing its own cartridge like a barrel. It has touched everything."""
import kit as k

SHOT = dict(az=24, el=9)
P = k.Pose(x=5, y=-7, about=(0, 0, .25))
FY = -.20


def build():
    m = k.Model("toner_imp", "minion")
    m.part("body", (0, 0, .30), pose=P).add(_cartridge(), _spill())
    _head(m)
    _arms(m)
    _legs(m)
    _tail(m)
    m.marker("fx_cast", (-.4, -.5, .9))
    m.marker("fx_hit", (0, -.3, .8))
    return m


def _cartridge():
    """Worn upside down. The drum light-shutter is long gone."""
    g = k.box(.56, .36, .46, .035, 3, "graphite", taper=(1.10, 1.06)).at(0, 0, .46)
    g += k.box(.60, .30, .05, .015, 2, "graphite").at(0, 0, .245) + k.box(.66, .06, .05, .012, 2, "dark_steel").at(0, -.175, .69).both("y")
    drum = k.cyl(.060, .54, .006, 18, "teal").stand("left").at(-.27, FY + .012, .33)
    g += drum + k.box(.62, .05, .035, .01, 1, "graphite").at(0, FY + .005, .405)
    side = k.gear(.085, 16, .028, "brass", 4).at(0, 0, 0) + k.gear(.046, 10, .024, "bone", 0).at(.105, 0, .055) + k.bolt(.02, .03).at(0, -.025, 0)
    g += side.face("left").at(.295, -.03, .36) + k.disc(.05, "black_glass", 12).face("right").at(-.293, 0, .40)
    g += k.label(.26, .15, "MAGENTA", bar="magenta", lines=1, seed=3).ry(-5).at(-.10, FY + .010, .545) + k.led(.013, "led_red").at(.245, FY + .010, .605)
    g += k.print_text("EMPTY?", .040, "label").at(.155, FY + .008, .605)
    # hand prints
    for x, z, a in ((.15, .480, 24),):
        palm = k.poly(k.circle2(.036, 9), "magenta", .003) + k.Geo.join(k.poly(k.rect2(.017, .055, .008, 2, 0, .056), "magenta", .003).ry(-36 + i * 24) for i in range(4))
        g += palm.ry(a).at(x, FY + .008, z)
    return g + k.handle(.24, .07, .013, "graphite").face("back").at(0, .19, .50)


def _spill():
    """Powder over the rim, on its way out."""
    balls = [((x, y, .70), .085) for x in (-.20, -.07, .07, .20) for y in (-.10, .06)]
    balls += [((-.21, -.175, .66), .055), ((-.21, -.19, .60), .045), ((-.21, -.195, .53), .040), ((.02, -.18, .67), .055), ((.03, -.195, .62), .040),
              ((.285, -.05, .66), .055), ((.30, -.05, .57), .042), ((.305, -.05, .49), .036), ((.30, -.05, .43), .030)]
    return k.blob(balls, .037, "magenta", 2)


def _head(m):
    h = m.part("head", (0, 0, .78), "body", pose=P)
    skull = [((0, -.02, .94), .235), ((.14, -.08, .86), .145), ((-.14, -.08, .86), .145), ((0, -.10, .82), .13), ((0, .03, .78), .13)]
    ears = [((.24, 0, .97), .065), ((.31, .01, 1.01), .050), ((.38, .02, 1.055), .032)]
    ears += [((-x, y, z), r) for (x, y, z), r in ears]
    h.add(k.blob(skull + ears, .039, "magenta", 2))
    for s, curl, l in ((1, 70, .24), (-1, 95, .21)):
        h.add(k.claw(l, .055, curl, "toner").rz(180).rot(x=-20, y=s * 26).at(s * .115, -.02, 1.115))
    # grin
    mouth = [(-.150, .035), (-.10, -.035), (0, -.062), (.10, -.035), (.165, .055), (.09, .018), (0, .004), (-.09, .014)]
    h.add(k.slab(mouth, .03, .006, mat="black_glass", back=False).rx(-6).at(0, -.232, .845))
    for x, z, l in ((-.10, .012, .036), (-.055, .006, .030), (.0, .002, .034), (.055, .006, .028), (.105, .022, .040)):
        h.add(k.box(.030, .016, l, .003, 1, "bone", taper=(.35, .6)).rx(180).at(x, -.264, .845 + z - l / 2))
    e = m.part("eye_pair", (0, -.10, .96), "head", pose=P)
    for s, w, hgt in ((1, .115, .080), (-1, .100, .062)):
        lamp = k.slab([(-w / 2, -hgt / 2), (w / 2, -hgt / 2), (w / 2, hgt / 2 + .012) if s > 0 else (w / 2, hgt * .05), (-w / 2, hgt * .05) if s > 0 else (-w / 2, hgt / 2 + .012)], .022, .006, mat="led_amber", back=False)
        rim = k.slab(k.rect2(w + .035, hgt + .045, .02, 2, 0, .003), .012, .004, mat="toner", back=False)
        e.add((rim + lamp + k.slab(k.rect2(.022, hgt * .62, .008, 2), .026, .003, mat="black_glass", back=False).at(-s * .016, 0, -.010)).rot(x=-4, z=s * 14).at(s * .098, -.236, .965))


def _arms(m):
    specs = (("arm_L", 1, P((.27, -.02, .68)), (.46, -.10, .60), (.52, -.27, .76), (.10, -.12, 1), -20),
             ("arm_R", -1, P((-.27, -.02, .68)), (-.47, -.12, .56), (-.42, -.36, .60), (-.10, -.75, .55), 10))
    for name, s, sh, el, wr, aim, roll in specs:
        g = k.lumpy(k.tube([sh, el, wr], .040, 9, "magenta", 5, size=lambda t: 1.1 - .25 * t), .012, 16, 2 + s)
        hand = k.hand(.135, "open", "magenta", "toner")
        g += (hand if s > 0 else hand.mirror()).aim(aim, roll).at(*wr)
        m.part(name, sh, "body").add(g)
    # a handful, ready to blow
    puff = k.blob([((-.44, -.56, .74), .060), ((-.38, -.58, .77), .050), ((-.49, -.58, .77), .045), ((-.43, -.60, .81), .048), ((-.41, -.53, .70), .045)], .028, "magenta", 0)
    m.parts["arm_R"].add(k.lumpy(puff, .016, 22, 4))


def _legs(m):
    for name, s, y in (("leg_L", 1, -.02), ("leg_R", -1, .05)):
        hip, foot = (s * .15, 0, .28), (s * .20, y, 0)
        g = k.lumpy(k.tube([hip, (s * .20, y - .02, .16), (s * .20, y, .05)], .052, 9, "magenta", 4), .010, 16, 5)
        g += k.box(.15, .23, .075, .03, 2, "magenta", taper=(.75, .7), shift=(0, .02)).at(foot[0], y - .045, .0385)
        g += k.Geo.join(k.box(.036, .05, .036, .010, 1, "toner", taper=(.7, .7)).at(foot[0] + dx, y - .165, .020) for dx in (-.045, 0, .045))
        m.part(name, hip).add(g)
    prints = k.Geo()
    for x, y, a in ((.30, .34, 14), (-.12, .52, -8), (.24, .74, 20)):
        prints += (k.poly(k.rect2(.10, .16, .04, 3), "magenta", .002) + k.row(k.poly(k.circle2(.018, 7), "magenta", .002), 3, (.042, 0, 0)).at(0, 0, -.105)).face("top").rz(a).at(x, y, 0)
    m.parts["leg_L"].add(prints)


def _tail(m):
    root = P((-.05, .18, .34))
    pts = [root, (-.10, .36, .30), (-.26, .50, .42), (-.30, .46, .64), (-.42, .36, .78)]
    t = m.part("tail_1", root, "body")
    t.add(k.tube(pts, .024, 7, "magenta", 5, size=lambda f: 1.2 - .5 * f))
    tip = k.slab([(-.075, 0), (0, .035), (.075, 0), (0, .16)], .035, .010, mat="toner").at(0, .0175, 0)
    t.add(tip.aim((-.55, -.35, .65)).at(-.41, .365, .765))
