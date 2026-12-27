"""Paralegal: a lever-arch file doing all the encryption, unpaid. The finger hole is a mouth. It has been open since Tuesday."""
import kit as k
from models.fan_wraith import open_lathe
from models.ransomware_esq import curl, gold_key, shoe

SHOT = dict(az=26, el=8)
P = k.Pose(x=5, y=4, z=14, about=(0, 0, .30))
W, H, D, Z0 = .34, .74, .46, .28      # spine width, height, depth of the binder
FY = -D / 2


def build():
    m = k.Model("paralegal", "minion")
    m.part("body", (0, 0, Z0), pose=P).add(_binder(), _papers(), _spine(), _wig())
    _eyes(m)
    _arms(m)
    _legs(m)
    m.marker("fx_cast", P((0, -.5, .8)))
    m.marker("fx_hit", P((0, -.25, .7)))
    return m


def _binder():
    """Marbled boards, metal shoes on the corners, one compression bar that gave up."""
    g = k.Geo()
    for s in (-1, 1):
        board = k.slab(k.rect2(D, H, .012, 2), .022, .006, mat="teal").face("left").at(s * (W / 2) - (.022 if s > 0 else 0), 0, Z0 + H / 2)
        g += board + k.slab(k.rect2(D * .62, H * .52, .01, 1), .003, 0, mat="lavender", back=False).face("left" if s > 0 else "right").at(s * (W / 2 + .0005), .02, Z0 + H * .52)
        for z in (Z0 + .02, Z0 + H - .02):
            g += k.box(.030, .09, .045, .006, 1, "steel").at(s * (W / 2 - .010), D / 2 - .042, z)
    g += k.label(.20, .15, "EXHIBIT B", bar="oxblood", lines=2, seed=6).face("left").rot(x=4).at(W / 2 + .0045, -.01, Z0 + .43)
    g += k.box(W, .024, H, .008, 2, "teal").at(0, FY + .012, Z0 + H / 2)
    return g


def _papers():
    """Four hundred pages. All of them are the same page, encrypted."""
    g = k.box(W - .06, D - .07, H - .05, .006, 1, "paper").at(0, .01, Z0 + H / 2 - .01)
    for i, (x, l, t, c) in enumerate(((-.10, .12, 5, "paper"), (-.045, .09, -7, "yellowed"), (.02, .15, 3, "paper"), (.07, .10, -4, "paper"), (.11, .13, 9, "yellowed"))):
        g += k.box(.004, .26, .30, 0, 1, c).rot(x=t).at(x, .04 + .01 * i, Z0 + H - .13 + l)
    for i, (z, c) in enumerate(((.16, "orange"), (.30, "teal"), (.44, "oxblood"), (.56, "brass"))):  # dividers
        g += k.box(.05, .07, .055, .006, 1, c).at(-.08 + i * .05, D / 2 - .01, Z0 + z)
    return g


def _spine():
    """Face. The label is the forehead, the pull ring is the mouth."""
    f = FY
    g = k.slab(k.rect2(W * .80, .36, .015, 2), .006, .002, mat="label", back=False).at(0, f, Z0 + .52) + k.quad(W * .80, .050, "oxblood", 0, Z0 + .675, .0068).at(0, f, 0)
    g += k.print_text("FILED", .040, "label").at(0, f - .0068, Z0 + .675) + k.quad(.17, .006, "graphite", 0, Z0 + .375, .0068).at(0, f, 0) + k.quad(.11, .006, "graphite", -.03, Z0 + .360, .0068).at(0, f, 0)
    g += open_lathe([(.062, 0), (.076, .006), (.076, .014), (.056, .020), (.050, .003)], 22, "steel", edge=(1, 2)).stand("front").at(0, f, Z0 + .235) + k.disc(.054, "rubber", 18, .003).at(0, f, Z0 + .235)
    return g + k.slab(k.round2([(-.030, -.044), (.030, -.044), (.024, -.010), (-.024, -.010)], .010, 2), .012, .004, mat="oxblood", back=False).at(0, f - .002, Z0 + .235)


def _wig():
    """Borrowed. It is not entitled to one."""
    g = k.Geo()
    z = Z0 + H + .015
    for i, y in enumerate((-.17, -.075, .02)):
        for x in (-.105, .105):
            g += curl(.050, .17, 10).rot(z=(i - 1) * 3).at(x, y, z + .012 * (i == 1))
    for s in (-1, 1):
        for i in range(2):
            g += curl(.046, .10, 10).rot(z=s * 10).at(s * (W / 2 + .035), -.13 + .01 * i, z - .075 - i * .085)
    return g


def _eyes(m):
    """Tired in two different directions."""
    e = m.part("eye_pair", (0, FY - .02, Z0 + .52), "body", pose=P)
    for s, r in ((1, .060), (-1, .052)):
        x = s * .072
        eye = k.cyl(r, .022, .006, 20, "paper").stand("front") + k.torus(r, .007, 20, 5, "graphite").stand("front").at(0, -.020, 0)
        eye += k.disc(r * .42, "black_glass", 12, .0235).at(-.008, 0, -.012) + k.disc(.007, "led_white", 6, .0245).at(-.002, 0, -.004)
        lid = [(-r, r * .10), (r, r * (.30 if s > 0 else -.02)), (r * .80, r * .66), (r * .30, r * .97), (-r * .30, r * .97), (-r * .80, r * .66)]
        e.add((eye + k.slab(lid, .028, .004, mat="card_stock", back=False)).at(x, FY - .004, Z0 + .52))
    e.add(k.box(.022, .012, .010, .002, 1, "graphite").at(0, FY - .020, Z0 + .53))


def _arms(m):
    """One rubber stamp, one key it is not allowed to use."""
    sh, el, wr = (W / 2, -.05, .72), (.34, -.04, .54), (.34, -.27, .60)
    a = m.part("arm_L", sh, "body", pose=P)
    a.add(k.limb([sh, el, wr], .026, .9, "graphite", "dark_steel", "brass"), k.ringcyl(.038, .02, .035, .008, 12, "paper").aim((0, -1, .2)).at(.34, -.225, .59), k.hand(.10, "grip", "bone", "putty").rot(x=66, z=8).at(*wr))
    stamp = k.lathe([(.0, .20), (.034, .185), (.038, .15), (.016, .11), (.018, .06), (.05, .05)][::-1], 14, "sepia", sharp=60) + k.box(.17, .10, .045, .008, 1, "graphite").at(0, 0, .030) + k.box(.16, .09, .014, .003, 1, "oxblood").at(0, 0, .002)
    a.add(stamp.rot(x=-14, y=6, z=8).at(.345, -.375, .53))
    sh, el, wr = (-W / 2, -.05, .72), (-.34, -.06, .56), (-.33, -.26, .72)
    a = m.part("arm_R", sh, "body", pose=P)
    a.add(k.limb([sh, el, wr], .026, .9, "graphite", "dark_steel", "brass"), k.ringcyl(.038, .02, .035, .008, 12, "paper").aim((0, -1, .8)).at(-.332, -.225, .69), k.hand(.10, "grip", "bone", "putty").mirror().rot(x=40, z=-8).at(*wr))
    hang = (-.335, -.375, .745)
    key = k.torus(.034, .005, 14, 5, "steel").stand("left").at(hang[0], hang[1], hang[2] - .03) + gold_key(.33).rot(z=30).at(hang[0], hang[1], hang[2] - .055)
    m.part("cable_key", P(hang), "arm_R").add(P(key))


def _legs(m):
    """Its good shoes. Its only shoes."""
    for name, s, y, yaw in (("leg_L", 1, -.06, 20), ("leg_R", -1, .06, -6)):
        hip, ank = (s * .09, .02, Z0 + .02), (s * .11, y, .08)
        g = k.segment(hip, ank, .034, .030, "cloth_dark", "tube") + k.joint(.036, .09, "graphite", "brass").at(*hip)
        m.part(name, hip).add(g + shoe(.36, "graphite", "bone").rz(yaw).at(ank[0], ank[1], 0))
