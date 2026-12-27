"""CRON JOB: exists for one moment and has been looking forward to it. Runs, exits, returns zero."""
import kit as k

from models import _common as c

SHOT = dict(az=26, el=7)
R, CZ = .285, .665
P = k.Pose(x=9, y=-4, z=12, about=(0, 0, .2))


def build():
    m = k.Model("cron_job", "minion")
    m.part("body", (0, .02, .42), pose=P).add(_case(), _bells(), _tag())
    _face(m)
    _hammer(m)
    _key(m)
    _arms(m)
    _legs(m)
    m.marker("fx_cast", P((0, -.5, .7)))
    m.marker("fx_hit", P((0, -.2, .65)))
    return m


def _case():
    prof = [(R * .55, -.19), (R * .88, -.175), (R * 1.04, -.12), (R * 1.09, -.02), (R * 1.09, .02), (R * 1.03, .035)]
    g = k.lathe(prof, 36, "oxblood", sharp=60, edge=(4,)).stand("front").at(0, 0, CZ)
    return g + c.dial(R * .94, "bone", "graphite", False, "brass", True).at(0, -.030, CZ)


def _bells():
    g = k.Geo()
    for s in (-1, 1):
        bell = k.lathe([(.128, 0), (.134, .010), (.126, .035), (.098, .080), (.050, .102), (.018, .106), (.018, .128), (0, .134)], 24, "brass", sharp=60, edge=(0, 1)) + k.cyl(.013, .11, .002, 8, "steel").at(0, 0, -.085)
        g += bell.ry(s * 34).at(s * .205, .03, CZ + R * .985)
    return g + k.tube([(-.20, .055, CZ + .33), (-.12, .055, CZ + .47), (0, .055, CZ + .515), (.12, .055, CZ + .47), (.20, .055, CZ + .33)], .012, 7, "steel", 4)


def _hammer(m):
    root = (0, .03, CZ + R * 1.04)
    h = m.part("antenna_hammer", root, "body", pose=P)
    h.add(k.cyl(.009, .13, .002, 7, "steel").at(*root), k.cyl(.034, .095, .010, 14, "dark_steel").stand("left").at(-.0475, .03, root[2] + .125))


def _face(m):
    """Five past. It has set its own hands so that it is always nearly time."""
    fy = -.052
    b = m.parts["body"]
    b.add(c.clock_hand(.200, .040, "graphite", .14, .011).ry(-38).at(0, fy + .012, CZ + .012), k.cyl(.020, .026, .006, 12, "brass").stand("front").at(0, fy + .010, CZ + .012))
    m.part("prop_second", (0, fy, CZ + .012), "body", pose=P).add(k.slab([(-.004, -.06), (.004, -.06), (.003, .225), (-.003, .225)], .005, .001, mat="led_red").at(0, fy - .012, CZ + .012), k.cyl(.012, .012, .003, 10, "oxblood").stand("front").at(0, fy - .010, CZ + .012))
    b.add(c.clock_hand(.245, .030, "graphite", .14, .010).ry(30).at(0, fy + .004, CZ + .012))
    for name, s in (("eye_L", 1), ("eye_R", -1)):
        at = (s * .098, fy + .006, CZ + .070)
        e = k.dome(.058, .034, 20, 4, "paper", base=False).stand("front") + k.torus(.058, .007, 20, 5, "graphite").stand("front") + k.dome(.030, .016, 14, 3, "black_glass", base=False).stand("front").at(.008, -.027, .010) + k.disc(.008, "led_white", 8, .044).at(.018, -.0005, .022)
        m.part(name, at, "body", pose=P).add(e.at(*at))
        b.add(k.box(.082, .018, .018, .007, 1, "graphite").ry(s * 14).at(s * .104, fy - .008, CZ + .158))
    grin = k.slab(k.round2([(-.100, .012), (-.086, -.045), (-.060, -.086), (-.030, -.104), (.030, -.104), (.060, -.086), (.086, -.045), (.100, .012)], .010, 2), .014, .004, mat="black_glass", back=False) + k.slab(k.round2([(-.086, .006), (-.080, -.020), (.080, -.020), (.086, .006)], .005, 1), .018, .003, mat="paper", back=False) + k.slab([(u * .042, -.062 + v * .022) for u, v in k.circle2(1, 12)], .017, .002, mat="oxblood", back=False)
    b.add(grin.at(0, fy + .012, CZ - .105))
    lip = k.slab(k.round2([(-.088, -.048), (-.064, -.092), (-.032, -.112), (.032, -.112), (.064, -.092), (.088, -.048)], .008, 2), .030, .008, mat="brass") + k.Geo.join(k.box(.027, .014, .024, .005, 1, "paper").at(x, -.018, -.041) for x in (-.058, -.029, 0, .029, .058))
    m.part("jaw", (0, fy + .070, CZ - .232), "body", pose=P).add(lip.at(0, fy + .012, CZ - .105))


def _tag():
    """The whole job description."""
    t = k.slab(k.rect2(.30, .098, .012, 2), .014, .004, mat="card_stock") + k.print_text("* * * * *", .062, "graphite", "mono").at(0, -.0142, -.006)
    back = k.label(.22, .14, "EXIT 0", bar="teal", lines=2).face("back").rot(y=-5).at(-.05, .176, CZ - .09)
    return t.rot(x=14, y=-5, z=4).at(.012, -.070, CZ - .345) + back + k.cyl(.040, .030, .006, 16, "brass").stand("back").at(0, .16, CZ + .06)


def _key(m):
    """Wound by hand. Its own hand."""
    at = (0, .19, CZ + .06)
    w = k.slab(k.round2([(-.105, -.045), (.105, -.045), (.105, .045), (-.105, .045)], .040, 4), .018, .005, [k.circle2(.024, 12, -.058, 0), k.circle2(.024, 12, .058, 0)], 1, "brass")
    m.part("prop_key", at, "body", pose=P).add(k.cyl(.016, .09, .003, 10, "brass").stand("back").at(*at), w.at(0, at[1] + .085, at[2]))


def _arms(m):
    """Elbows in. It has practised this."""
    for name, s, el, wr, aim in (("arm_L", 1, (.46, .10, .60), (.44, -.20, .70), (-.10, -.6, .9)), ("arm_R", -1, (-.44, -.10, .52), (-.40, .16, .42), (.10, .45, -.85))):
        sh = (s * .305, .0, CZ - .015)
        m.part(name, sh, "body", pose=P).add(c.arm([sh, el, wr], s, .026, "fist", .125, "paper", "bone", "steel", "brass", aim=aim))


def _legs(m):
    """Already running."""
    hip, knee, ank = (.115, .0, .42), (.150, -.225, .36), (.140, -.235, .175)
    m.part("leg_L", hip).add(k.limb([hip, knee, ank], .030, .9, "steel", "graphite", "brass"), k.foot(.115, .225, .080, "orange", "paper").rot(x=-24).at(ank[0], ank[1] - .015, ank[2] - .085))
    hip, knee, ank = (-.115, .0, .42), (-.135, -.02, .235), (-.130, .125, .085)
    m.part("leg_R", hip).add(k.limb([hip, knee, ank], .030, .9, "steel", "graphite", "brass"), k.foot(.115, .225, .080, "orange", "paper").at(ank[0], ank[1] - .015, 0))
