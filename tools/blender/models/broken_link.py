"""Broken Link: a chain that reared up to bite and found nothing at the end of itself. It says 404, with feeling."""
import math

import kit as k

from models import _common as c

SHOT = dict(az=22, el=8)
LOOK = k.Pose(x=9, y=-4, z=16, about=(0, -.05, .98))   # the head leans in and turns to the viewer
MATS = ("lavender", "dark_steel", "lavender", "lavender", "steel")


def build():
    m = k.Model("broken_link", "enemy")
    body = m.part("body", (0, .1, .1))
    body.add(_coil(), _sign())
    _head(m)
    _whip(m)
    m.marker("fx_cast", LOOK((0, -.5, 1.4)))
    m.marker("fx_hit", LOOK((0, -.2, 1.35)))
    return m


def _coil():
    """Two heavy turns on the floor that climb straight into the neck: one unbroken length, until the end."""
    pts = []
    for i in range(19):
        a = math.radians(196 + i * 33)
        r = .60 - i * .013
        pts.append((r * math.cos(a), r * math.sin(a) * .82 + .08, .116 + max(0, i - 10) * .017))
    pts += [(.10, .44, .30), (.17, .34, .50), (.13, .16, .70), (.05, .02, .88), (0, -.06, 1.06)]
    return c.chain(pts, .29, .19, .036, MATS, 45, 5, 7)


def _sign():
    """A removal notice. It moved permanently, and did not say where."""
    post = k.box(.05, .035, .74, .008, 1, "sepia").at(0, 0, .37) + k.lumpy(k.dome(.15, .06, 14, 4, "dust"), .03, 8, 3)
    arrow = k.slab([(-.36, 0), (-.24, -.10), (.24, -.10), (.24, .10), (-.24, .10)], .035, .008, mat="sepia")
    board = arrow + k.print_text("MOVED", .10, "paper").at(.02, -.035, .0) + k.screw(.011).at(.19, -.035, .06) + k.screw(.011).at(.19, -.035, -.06)
    return (post + board.ry(-7).at(0, -.018, .66)).rot(y=-6, z=-6).at(-.62, .40, .022)


def _broken(w=.80, h=.94, r=.064):
    """The big link, snapped at the top, both ends bent up like horns. Centred on the origin."""
    R = w / 2 - r
    pts = [(-R - .13, -.05, h * .52), (-R - .05, -.02, h * .42), (-R, 0, h * .24), (-R, 0, -.06)]
    pts += [(-R * math.cos(a), 0, -.12 - R * math.sin(a) * .94) for a in (math.pi * i / 6 for i in range(1, 6))]
    pts += [(R, 0, -.06), (R, 0, h * .20), (R + .03, .02, h * .34), (R + .15, .05, h * .43)]
    g = k.tube(pts, r, 12, "lavender", 4)
    for p, d in ((pts[0], (-.8, -.3, 1)), (pts[-1], (1, .25, .75))):  # bright torn metal
        spike = k.lathe([(r * 1.02, -.02), (r * 1.04, .02), (r * .74, .045), (r * .4, .10), (0, .13)], 9, "steel", sharp=30)
        g += k.lumpy(spike, .022, 16, 4).aim(d).at(*p)
    return g


def _head(m):
    cz, fy = 1.34, -.10
    h = m.part("head", (0, -.05, .98), "body", pose=LOOK)
    g = _broken().at(0, fy, cz)
    # the page it used to lead to, sprung between the two sides of the link
    w, ph = .60, .52
    pg = c.page(w, ph, "lavender", "Not found", .09)
    pg += k.slab(k.rect2(w * .92, ph * .74, .02, 2, 0, -.055), .010, .003, mat="black_glass", back=False).at(0, -.09, 0)
    pg += k.tape_strip(.15, .04, "yellowed", 3).ry(52).at(-w * .42, -.10, -ph * .40) + k.quad(.007, .13, "putty", lift=.1015).ry(28).at(.20, 0, -.19)
    pg += k.quad(.006, .10, "putty", lift=.1015).ry(-22).at(.232, 0, -.12)
    pg += k.vents(.34, .2, 5, "putty").face("back").at(0, 0, .02) + k.label(.2, .1, "GONE", lines=1, bar="oxblood").face("back").at(.12, .001, -.17)
    g += pg.at(0, fy - .03, cz + .02)
    for s in (-1, 1):
        g += k.spring(.028, .12, 5, .006).stand("left" if s > 0 else "right").at(s * .27, fy - .06, cz + .13)
        g += k.spring(.028, .12, 5, .006).stand("left" if s > 0 else "right").at(s * .27, fy - .06, cz - .12)
    h.add(g)
    # 4 0 4: two eyes and a mouth
    face_y = fy - .03 - .10
    for name, x in (("eye_L", .175), ("eye_R", -.175)):
        m.part(name, (x, face_y, cz), "head", pose=LOOK).add(k.text("4", .27, .014, "led_amber").at(x, face_y, cz - .005))
    lip = k.torus(.066, .021, 10, 8, "orange", 180)      # half a nought; the lower half is hinged under the chin
    fangs = k.teeth(.085, 3, .04, .016, "bone", .3, 2).rx(180).at(0, -.012, .068)
    throat = k.slab(k.circle2(.062, 16), .006, 0, mat="black_glass", back=False).scale(1, 1, 1.42)
    h.add((lip.rx(90).scale(1, 1, 1.42) + throat + fangs).at(0, face_y - .012, cz - .062))
    jaw = m.part("jaw", (0, face_y + .06, cz - .195), "head", pose=LOOK)
    jaw.add((lip.rz(180).rx(90).scale(1, 1, 1.42) + k.teeth(.075, 3, .030, .014, "bone", .3, 4).at(0, -.014, -.080)).at(0, face_y - .012, cz - .062))
    drip = c.chain([(0, fy, .92), (.01, fy - .05, .76), (0, fy - .06, .52)], .12, .075, .014, ("steel",), 0, 4, 6)
    tag = k.label(.13, .085, "404", lines=1, ink="oxblood").at(0, fy - .06, .50)
    m.part("cable_beard", (0, fy, .92), "head", pose=LOOK).add(drip, tag)


def _whip(m):
    """The other end of the break, swung like a flail."""
    root = (-.50, -.16, .14)
    t = m.part("tail_whip", root, "body")
    pts = [root, (-.80, -.28, .22), (-.98, -.26, .55), (-.92, -.16, .90), (-1.04, -.20, 1.18)]
    t.add(c.chain(pts, .25, .16, .031, ("lavender", "steel", "lavender"), 10, 5, 7))
    hook = k.tube([(.10, 0, .30), (.085, 0, .14), (.03, 0, .02), (-.05, 0, .02), (-.095, 0, .12), (-.08, 0, .22), (-.02, -.01, .30)], .034, 9, "lavender", 4)
    hook += k.lathe([(.035, 0), (.03, .03), (0, .075)], 8, "steel", sharp=30).aim((.4, 0, 1)).at(-.02, -.01, .30) + k.lathe([(.035, 0), (.028, .03), (0, .06)], 8, "steel", sharp=30).at(.10, 0, .30)
    t.add(hook.rot(y=-14, z=20).at(-.985, -.18, .985))
