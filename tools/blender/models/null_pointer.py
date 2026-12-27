"""NULL: there is nothing there, and it is pointing at you. The outline is only a courtesy."""
import math

import kit as k

SHOT = dict(az=26, el=6)
P = k.Pose(x=5, y=4, z=20, about=(0, 0, .6))
S, DEPTH = .118, .185                                    # one pixel of cursor, and how thick nothing is
# the classic arrow, tip up and to the left, in pixels
ARROW = ((0, 0), (0, -11), (2.6, -8.6), (4.4, -12.6), (6.5, -11.7), (4.7, -7.8), (8.1, -7.8))
WALL = .034                                              # the outline, and nothing behind it


def build():
    m = k.Model("null_pointer", "enemy")
    m.part("body", (0, 0, .75), pose=P).add(_frame(), _wires())
    _eyes(m)
    _arms(m)
    _legs(m)
    _tag(m)
    m.marker("fx_cast", P((-.2, -.9, 1.2)))
    m.marker("fx_hit", P((0, -.2, 1.1)))
    return m


def _pt(i):
    x, z = ARROW[i % len(ARROW)]
    return (-.42 + x * S, 1.850 + z * S)


def _inset(d):
    """The arrow drawn d further in (or out, if negative)."""
    n, out = len(ARROW), []
    for i in range(n):
        (ax, az), (bx, bz), (cx, cz) = _pt(i - 1), _pt(i), _pt(i + 1)
        u, v = (bx - ax, bz - az), (cx - bx, cz - bz)
        lu, lv = math.hypot(*u), math.hypot(*v)
        nu, nv = (-u[1] / lu, u[0] / lu), (-v[1] / lv, v[0] / lv)   # inward: the outline runs anticlockwise
        f = d / (1 + nu[0] * nv[0] + nu[1] * nv[1])
        out.append((bx + (nu[0] + nv[0]) * f, bz + (nu[1] + nv[1]) * f))
    return out


def _march(a, b, thick, deep, dash=.115, gap=.030, phase=0, mats=("black_glass", "bone")):
    """Selection marquee: blocks marching from a to b, always one step ahead."""
    d = [q - p for p, q in zip(a, b)]
    l = math.sqrt(sum(v * v for v in d))
    n = max(1, round(l / (dash + gap)))
    at = lambda f: tuple(p + v * f for p, v in zip(a, d))
    g = k.Geo()
    for i in range(n):
        f0, f1 = (i + gap / 2 / (dash + gap)) / n, (i + 1 - gap / 2 / (dash + gap)) / n
        g += k.sweep(k.rect2(thick, deep, min(thick, deep) * .22, 1), [at(f0), at(f1)], mats[(i + phase) % 2], up=(0, -1, 0), sharp=40)
    return g


def _frame():
    """A cursor with the middle taken out. The ants went on without it."""
    deep = DEPTH + .022
    g = k.slab(_inset(0), deep, .008, [_inset(WALL)], 1, "bone").at(0, deep / 2, 0)
    rim, n = _inset(-.030), len(ARROW)
    for i in range(n):
        (x0, z0), (x1, z1) = rim[i], rim[(i + 1) % n]
        l = math.hypot(x1 - x0, z1 - z0)
        t = .034 / l
        a, b = (x0 + (x1 - x0) * t, 0, z0 + (z1 - z0) * t), (x1 - (x1 - x0) * t, 0, z1 - (z1 - z0) * t)
        g += _march(a, b, .058, DEPTH, phase=i)
        g += k.box(.074, DEPTH + .024, .074, .014, 2, "bone").ry(-math.degrees(math.atan2(z1 - z0, x1 - x0))).at(x0, 0, z0)
    return g


def _wires():
    """All that is holding the eyes up is an assumption."""
    g = k.Geo()
    for a, b in (((-.215, 1.290), (-.40, 1.47)), ((-.215, 1.290), (-.40, 1.10)), ((.070, 1.225), (.105, 1.40)), ((.070, 1.225), (.115, .985))):
        g += k.tube([(a[0], -.02, a[1]), (b[0], -.03, b[1])], .0070, 5, "steel", 0)
    return g


def _eyes(m):
    """Lit round the edge. The middle has been returned."""
    for name, x, z, r, tilt in (("eye_L", .070, 1.225, .085, -15), ("eye_R", -.215, 1.290, .098, 13)):
        at = (x, -.05, z)
        g = k.lathe([(r * .5, -r * .95), (r * 1.0, -r * .5), (r * 1.10, 0), (r * 1.06, r * .20), (r * .94, r * .24)], 22, "graphite", sharp=50)
        g += k.ringcyl(r * .93, r * .60, r * .10, .004, 22, "led_red", True).at(0, 0, r * .16) + k.dome(r * .62, r * .10, 18, 3, "black_glass", base=False).at(0, 0, r * .17)
        lid = k.box(r * 2.45, r * .62, r * .42, .012, 2, "bone").at(0, -r * .10, r * .92).ry(tilt)
        m.part(name, at, "body", pose=P).add((g.stand("front") + lid).at(*at))


def _arms(m):
    """Point, and a shrug."""
    x, z = _pt(6)
    sh, el, wr = (x - .02, -.02, z + .02), (.72, -.24, .84), (.47, -.60, 1.02)
    a = m.part("arm_L", sh, "body", pose=P)
    a.add(_march(sh, el, .056, .056, .080, .026), _march(el, wr, .056, .056, .080, .026, 1), k.sphere(.056, 14, 9, "bone").at(*sh), k.sphere(.052, 14, 9, "bone").at(*el))
    a.add(k.lathe([(.050, 0), (.074, .010), (.074, .052), (.056, .064)], 16, "oxblood", sharp=50).aim((-.40, -.55, .20)).at(*wr), k.hand(.245, "point", "paper", "bone").mirror().rz(20).aim((-.30, -1, .06)).at(wr[0] - .040, wr[1] - .055, wr[2] + .020))
    sh, el, wr = (_pt(1)[0] + .01, -.02, 1.13), (-.70, -.12, .90), (-.76, -.38, 1.10)
    b = m.part("arm_R", sh, "body", pose=P)
    b.add(_march(sh, el, .056, .056, .080, .026), _march(el, wr, .056, .056, .080, .026, 1), k.sphere(.056, 14, 9, "bone").at(*sh), k.sphere(.052, 14, 9, "bone").at(*el), k.lathe([(.046, 0), (.066, .010), (.066, .045), (.050, .055)], 16, "oxblood", sharp=50).aim((-.35, -.7, .75)).at(*wr), k.hand(.200, "open", "paper", "bone").rz(200).aim((-.45, -.6, .55)).at(wr[0] - .02, wr[1] - .03, wr[2] + .03))


def _legs(m):
    """Shoes are an outline too. Consistency matters when you do not exist."""
    side = [(-.150, 0), (.215, 0), (.215, .075), (.150, .118), (.050, .150), (-.035, .185), (-.150, .185)]
    hole = [(-.105, .055), (.165, .055), (.165, .066), (.125, .082), (.030, .110), (-.048, .142), (-.105, .142)]
    shoe = k.slab(k.round2(side, .022, 2), .150, .014, [hole], 1, "bone").at(0, .075, 0) + k.slab([(-.158, 0), (.224, 0), (.224, .030), (-.158, .030)], .166, .008, seg=1, mat="black_glass").at(0, .083, 0)
    for name, hip, knee, ank in (("leg_L", (.235, -.01, .395), (.35, -.19, .34), (.29, .02, .215)), ("leg_R", (-.21, .01, .715), (-.33, -.15, .47), (-.22, .05, .215))):
        g = _march(hip, knee, .058, .058, .080, .026) + _march(knee, ank, .058, .058, .080, .026, 1) + k.sphere(.054, 14, 9, "bone").at(*knee) + k.sphere(.050, 14, 9, "bone").at(*hip)
        sock = k.lathe([(.050, 0), (.060, .008), (.060, .055), (.046, .066)], 16, "oxblood", sharp=50).at(ank[0], ank[1], .165)
        m.part(name, hip).add(g, sock, shoe.rz(-90).at(ank[0], ank[1] - .080, 0))


def _tag(m):
    """Address of the previous owner."""
    x, z = _pt(3)
    at = (x + .02, -DEPTH / 2 - .035, z - .02)
    m.parts["body"].add(k.torus(.024, .006, 12, 5, "brass").stand("front").at(*at))
    t = m.part("antenna_tag", at, "body", pose=P)
    tag = k.slab(k.round2([(-.115, -.235), (.115, -.235), (.115, -.035), (.055, .022), (-.055, .022), (-.115, -.035)], .014, 2), .012, .003, [k.circle2(.014, 8, 0, -.014)], 1, "card_stock") + k.print_text("0x0", .098, "oxblood", "mono").at(0, -.0122, -.118) + k.quad(.16, .009, "graphite", 0, -.190, .0132)
    t.add(k.cyl(.0045, .050, 0, 5, "bone").at(at[0], at[1], at[2] - .050), tag.rot(y=6, z=10).at(at[0], at[1], at[2] - .048))
