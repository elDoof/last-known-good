"""Trace Runner: a bead of solder on one wheel, late with somebody's voltage. It leaves a trace."""
import kit as k

SHOT = dict(az=36, el=8)
R = .33
AX = (0, .06, R)
P = k.Pose(x=17, about=AX)                      # everything above the axle leans into it


def build():
    m = k.Model("trace_runner", "enemy")
    m.part("body", (0, .02, .72), pose=P).add(_blob(), _fork(), _satchel(), _smile())
    w = m.part("fan_wheel", AX, rot=(0, 0, 90))
    w.add_local(_wheel())
    _goggles(m)
    _arms(m)
    _flag(m)
    _scarf(m)
    m.part("leg_trace", (0, .4, 0)).add(_trace())
    m.marker("fx_cast", (-.4, -.9, 1.0))
    m.marker("fx_hit", (0, -.4, .95))
    return m


def _blow(c):
    """Bend the peak backwards, harder the higher it gets."""
    t = (c[:, 2] - 1.05).clip(0, None)
    c[:, 1] += t * .35 + t * t * 1.5
    c[:, 2] -= t * t * .55
    return c


def _blob():
    """Solder with a peak, blown back by how fast it is not stopping."""
    prof = [(.20, .62), (.30, .64), (.385, .74), (.405, .86), (.375, 1.00), (.30, 1.12), (.205, 1.22), (.125, 1.31), (.07, 1.40), (.035, 1.49), (0, 1.55)]
    return k.lumpy(k.lathe(prof, 30, "steel", sharp=80).warp(_blow), .022, 3.5, 4)


def _wheel():
    """Rubber on the outside, plated through on the inside. Axle along local Y."""
    g = k.wheel(R, .13, "rubber", "copper", 6).rz(90)
    pads = k.ring(k.disc(.028, "gold_pin", 10).at(0, 0, R * .56), 6, "y", 30)
    lug = k.box(.13, .030, .022, .004, 1, "rubber").at(0, 0, R + .002)
    return g + pads.at(0, -.056, 0) + pads.rz(180).at(0, .056, 0) + k.ring(lug.rz(90), 22, "y")


def _fork():
    g = k.Geo()
    for s in (-1, 1):
        x = s * .125
        g += k.tube([(x, AX[1], AX[2]), (x * 1.05, .06, .50), (x * 1.25, .05, .68)], .030, 8, "copper", 4)
        g += k.bolt(.045, .03, "brass").face("left" if s > 0 else "right").at(x + s * .01, AX[1], AX[2]) + k.spring(.045, .20, 5, .010, "dark_steel").at(x * 1.12, .055, .47)
    return g + k.cyl(.215, .07, .02, 20, "graphite").at(0, .04, .60)


def _smile():
    """Coming through."""
    pts = [(-.10, .012), (-.05, -.022), (.03, -.030), (.10, -.004), (.135, .036), (.10, .018), (.03, -.004), (-.05, .000)]
    return k.slab(pts, .02, .005, mat="black_glass", back=False).rx(-3).at(0, -.383, .835)


def _goggles(m):
    """Goggles down. One lens is from a different pair."""
    z = 1.005
    g = m.part("eye_pair", (0, -.10, z), "body", pose=P)
    g.add(k.lathe([(.372, -.028), (.385, -.022), (.375, .022), (.360, .028)], 30, "rubber", sharp=40).at(0, 0, z))
    for s in (-1, 1):
        r = .125 if s > 0 else .108
        cup = k.lathe([(r * .98, 0), (r * 1.12, .02), (r * 1.12, .075), (r, .09), (r * .86, .085), (r * .84, .05)], 22, ["orange" if s > 0 else "brass"] * 3 + ["steel"] * 2, edge=(2,)).stand("front")
        glass = k.dome(r * .85, .022, 20, 3, "black_glass", False).stand("front").at(0, -.052, 0)
        look = k.slab(k.rect2(r * .95, r * .50, r * .2, 3), .010, .003, mat="led_amber", back=False).ry(-s * 13).at(-s * .006, -.073, -.004)
        g.add((cup + glass + look).rot(x=-3, z=s * 15).at(s * .132, -.318, z))
    g.add(k.box(.06, .04, .035, .01, 2, "graphite").at(0, -.40, z))


def _satchel():
    """Three deliveries it has not mentioned."""
    bag = k.box(.50, .24, .34, .04, 2, "tarp", taper=(1.04, 1.1)).at(0, 0, .17)
    bag += k.slab(k.rect2(.52, .20, .03, 2), .022, .008, mat="tarp").face("back").at(0, .128, .265) + k.box(.07, .04, .06, .01, 1, "brass").at(0, .142, .185)
    bag += k.box(.15, .13, .16, .010, 1, "card_stock").rot(y=9).at(-.12, .02, .37) + k.box(.11, .10, .22, .010, 1, "card_stock").rot(y=-7).at(.08, .03, .38) + k.capacitor(.045, .20, "teal").rot(y=16).at(.18, .0, .28)
    return bag.rot(x=-20).at(0, .43, .70)


def _parcel():
    """The parcel is always voltage."""
    g = k.box(.34, .27, .25, .014, 2, "card_stock").at(0, 0, .125)
    g += k.box(.065, .276, .256, .004, 1, "yellowed").at(0, 0, .125)
    bolt = [(.012, .075), (-.045, -.008), (-.006, -.008), (-.020, -.075), (.045, .016), (.006, .016), (.030, .075)]
    lab = k.slab(k.rect2(.17, .17, .012, 2), .002, 0, mat="label", back=False) + k.slab(bolt, .0035, 0, mat="orange", back=False)
    g += lab.ry(-6).at(-.07, -.137, .13) + k.print_text("5 V", .075, "oxblood").at(.10, -.139, .145) + k.print_text("LIVE", .032, "graphite").at(.10, -.139, .085)
    return g + lab.scale(.9).face("left").at(.171, 0, .13)


def _arms(m):
    """One hand on the delivery, the other keeping up."""
    sh, el, wr = P((-.36, -.04, .86)), (-.64, -.36, .70), (-.56, -.72, .78)
    a = m.part("arm_R", sh, "body")
    a.add(k.limb([sh, el, wr], .040, .9, "dark_steel", "graphite", "orange"))
    a.add(k.slab(k.rect2(.17, .15, .03, 2), .035, .01, mat="rubber").face("top").at(wr[0] - .10, wr[1] - .02, wr[2] + .055), _parcel().rot(z=20, y=-3).at(wr[0] - .12, wr[1] - .02, wr[2] + .058))
    a.add(k.Geo.join(k.box(.030, .045, .11, .010, 1, "rubber").rot(y=8).at(wr[0] + .070, wr[1] - .05 + i * .05, wr[2] + .10) for i in range(3)))
    sh, el, wr = P((.36, .04, .86)), (.60, .24, .74), (.74, .50, .92)
    a = m.part("arm_L", sh, "body")
    a.add(k.limb([sh, el, wr], .040, .9, "dark_steel", "graphite", "orange"), k.hand(.15, "open", "rubber", "graphite").aim((.25, .55, .75), -40).at(*wr))


def _flag(m):
    base = P((-.20, .50, .98))
    a = m.part("antenna_flag", base, "body")
    top = (base[0] - .05, base[1] + .34, base[2] + .58)
    a.add(k.tube([base, (base[0] - .01, base[1] + .10, base[2] + .32), top], .010, 6, "steel", 5), k.spring(.022, .09, 5, .006).at(*base))
    pen = k.slab([(0, 0), (.30, .085), (0, .17)], .010, .003, seg=1, mat="orange")
    a.add(pen.rot(z=70).at(top[0], top[1], top[2] - .17))


def _scarf(m):
    """Ribbon cable, because it was cold when it set off."""
    x, y, z = root = P((.10, .33, 1.03))
    t = m.part("tail_scarf", root, "body")
    t.add(k.ribbon([(x - .02, y - .06, z - .02), (x + .06, y + .14, z + .03), (x + .10, y + .34, z - .06), (x + .22, y + .54, z + .02), (x + .24, y + .76, z - .05)], .15, 8, up=(.25, 0, 1), sub=4))


def _trace():
    """Where it has been, etched."""
    w = .045
    pts = [(0, .02), (0, .52), (.20, .74), (.20, 1.02)]
    left, right = [(x - w, y) for x, y in pts], [(x + w, y) for x, y in pts]
    g = k.slab(left + right[::-1], .010, .003, seg=1, mat="copper").face("top").at(0, 0, .0005)
    pad = k.slab(k.circle2(.095, 20), .012, .003, [k.circle2(.040, 12)], 1, "gold_pin").face("top")
    return g + pad.at(.20, 1.06, .0005)
