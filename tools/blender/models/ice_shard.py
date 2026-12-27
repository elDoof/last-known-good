"""Ice Shard: condensation with ambition. Somebody's chip is still in there, and it is awake."""
import math

import kit as k
from models.absolute_zero import crystal

SHOT = dict(az=26, el=8)
P = k.Pose(x=4, y=-5, z=16, about=(0, 0, .15))


def build():
    m = k.Model("ice_shard", "minion")
    m.part("body", (0, 0, .30), pose=P).add(_window(), _cluster(), _chip(), _snow())
    _eyes(m)
    _arms(m)
    _crumbs(m)
    _feet(m)
    m.marker("fx_cast", P((0, -.5, .62)))
    m.marker("fx_hit", P((0, -.2, .55)))
    return m


def _window():
    """The big one: a thick frame of ice, sawn off at the front so the prisoner can see out."""
    o = [(-.20, .16), (-.06, .13), (.13, .14), (.25, .28), (.29, .58), (.17, .90), (.03, 1.16), (-.10, .93), (-.27, .66), (-.28, .34)]
    g = k.slab(o, .30, .055, seg=1, mat="ice").at(0, .16, 0)
    inner = [(x * .74 + .003, (z - .56) * .72 + .545) for x, z in o]
    return g + k.slab(inner, .012, .004, seg=1, mat="frost", back=False).at(0, -.138, 0)


def _cluster():
    """Everything that froze on afterwards."""
    g = k.Geo()
    for x, y, z, r, h, rx, ry, c in ((.23, .02, .20, .125, .66, -4, 27, "ice"), (-.24, .05, .22, .115, .58, 6, -30, "ice"), (.12, .13, .24, .135, .82, -16, 12, "ice"), (-.12, .15, .24, .12, .74, -20, -14, "frost"),
                                    (.31, -.06, .17, .075, .36, 22, 50, "frost"), (-.30, -.06, .19, .070, .34, 24, -52, "ice"), (.02, .22, .22, .10, .50, -48, 4, "ice"), (.17, -.12, .15, .055, .22, 38, 22, "ice")):
        g += crystal(r, h, c).rot(x=rx, y=ry).at(x, y, z)
    return g + k.lumpy(k.hull([(math.cos(a) * .27, math.sin(a) * .21 + .03, z) for a in (math.tau * i / 9 for i in range(9)) for z in (.13, .27)], .03, 2, "ice"), .015, 7, 4)


def _chip():
    """Square package, legs out, holding very still."""
    body = k.box(.30, .045, .30, .012, 1, "graphite")
    pin = k.box(.022, .012, .055, 0, 1, "gold_pin").at(0, 0, .172)
    legs = k.row(pin, 5, (.052, 0, 0))
    g = body + k.ring(legs, 4, "y") + k.disc(.016, "putty_dark", 10, .0235).at(-.115, 0, .115)
    # mouth: a row of pads, not happy
    g += k.Geo.join(k.quad(.024, .022, "frost", (i - 2) * .034, -.082 - .012 * abs(i - 2), .0235) for i in range(5))
    return g.rot(y=8).at(.0, -.158, .56)


def _eyes(m):
    e = m.part("eye_pair", (0, -.18, .59), "body", pose=P)
    for s in (-1, 1):
        o = [(-.050, -.036), (.050, -.036), (.050, .012), (-.050, .034)]
        eye = k.slab(o, .014, .004, mat="led_white", back=False)
        lid = k.slab([(-.060, .032), (.060, .008), (.060, .030), (-.060, .056)], .024, .006, mat="graphite", back=False)
        g = eye + lid + k.quad(.020, .030, "black_glass", .012, -.014, .0146)
        g = g if s < 0 else g.mirror()
        e.add(g.at(s * .076, 0, 0).rot(y=8).at(.0, -.181, .60))


def _arms(m):
    """Twig arms, except the twigs are leads and the mittens are ice."""
    for name, s in (("arm_L", 1), ("arm_R", -1)):
        sh, el, wr = (s * .27, -.05, .50), (s * .42, -.12, .42), (s * (.47 if s > 0 else .43), -.27, .56 if s > 0 else .47)
        a = m.part(name, sh, "body", pose=P)
        g = k.limb([sh, el, wr], .016, .9, "steel", "graphite", "brass")
        mitt = crystal(.050, .17) + crystal(.030, .11).rot(y=38).at(.02, 0, .02) + crystal(.030, .11).rot(y=-38).at(-.02, 0, .02) + k.cyl(.026, .03, .006, 8, "brass").at(0, 0, -.012)
        a.add(g + mitt.rot(x=24 if s > 0 else 50, y=s * 10).at(*wr))


def _snow():
    g = k.Geo()
    for x, y, z, r, s, sd in ((.03, .06, .985, .065, .45, 1), (.36, .02, .62, .06, .5, 2), (-.33, .05, .64, .06, .5, 3), (-.15, -.08, .845, .055, .4, 4), (.17, .11, .98, .055, .45, 5)):
        g += k.lumpy(k.sphere(r, 10, 6, "frost", s), .018, 16, sd).at(x, y, z)
    return g


def _crumbs(m):
    """A slow orbit of itself."""
    o = m.part("orbit_crumbs", (0, .02, .74), "body")
    for i, (r, z, h, c) in enumerate(((.50, .86, .13, "ice"), (.54, .70, .10, "frost"), (.47, .96, .09, "ice"), (.56, .58, .11, "ice"))):
        a = math.radians(-64 + i * 91)
        o.add(crystal(h * .30, h, c, 5).at(0, 0, -h / 2).rot(x=20 * i, y=35 - 25 * i).at(r * math.cos(a), r * math.sin(a) + .02, z))


def _feet(m):
    """Points down. It stands on its nerves."""
    for name, x, y, yaw in (("leg_L", .13, -.07, 12), ("leg_R", -.13, .06, -6)):
        g = k.segment((x, y, .20), (x * 1.15, y - .02, .07), .030, .024, "steel", "piston") + k.cyl(.040, .03, .006, 10, "brass").at(x * 1.15, y - .02, .06)
        g += (k.hull([(-.075, .07, 0), (.075, .07, 0), (.085, -.06, 0), (-.085, -.06, 0), (0, -.155, 0), (-.05, .05, .075), (.05, .05, .075), (0, -.07, .06)], .012, 1, "ice")).rz(yaw).at(x * 1.15, y - .02, 0)
        m.part(name, (x, y, .20)).add(g)
