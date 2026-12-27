"""Hardware: paper, card, labels and the bins they end up in."""
import math

import kit as k
from items.shapes import crumple, flat, item, padlock, ring, show, star

np = k.np


@item("spare_paper_tray")
def spare_paper_tray():
    """Printer cassette with a thick ream in it."""
    g = k.box(1.04, .84, .04, .01, 1, "putty_dark").at(0, 0, .02) + k.box(1.10, .08, .30, .03, 3, "putty").at(0, -.44, .15)
    g += k.Geo.join(k.box(.05, .84, .20, .015, 2, "putty_dark").at(s * .52, 0, .10) for s in (1, -1)) + k.box(1.08, .05, .20, .015, 2, "putty_dark").at(0, .42, .10)
    g += k.box(.36, .03, .10, .03, 3, "graphite").at(0, -.475, .19) + k.box(.10, .02, .045, .01, 1, "teal").at(.40, -.482, .21)
    rng = np.random.default_rng(2)
    stack = [k.box(.90, .68, .030, .003, 1, "paper").rz(rng.uniform(-2.2, 2.2)).at(rng.uniform(-.012, .012), .02, .065 + i * .036) for i in range(8)]
    return flat(g + k.Geo.join(stack), 20, -6)


@item("waste_paper_bin")
def waste_paper_bin():
    """Wire basket, over full."""
    r = lambda z: .27 + .11 * z / .68  # noqa: E731
    rods = k.Geo.join(k.segment((r(0) * math.cos(a), r(0) * math.sin(a), .02), (r(.68) * math.cos(a), r(.68) * math.sin(a), .68), .013, .013, "graphite")
                      for a in (math.tau * i / 18 for i in range(18)))
    g = rods + k.Geo.join(k.torus(r(z), t, 36, 8, "graphite").at(0, 0, z) for z, t in ((.02, .028), (.24, .013), (.46, .013), (.68, .032)))
    g += k.cyl(.27, .02, .004, 28, "graphite")
    inside = [(.10, .05, .18), (-.12, -.06, .20), (.04, -.12, .38), (-.10, .10, .42), (.14, .02, .52), (-.12, -.10, .56)]
    top = [(-.20, -.10, .74), (.17, -.14, .76), (.02, .12, .80), (-.03, -.12, .93), (.21, .10, .82)]
    balls = [crumple(.155, i).at(*p) for i, p in enumerate(inside + top)] + [crumple(.14, 21).at(.50, -.22, .12), crumple(.11, 22, "label").at(-.44, -.26, .10)]
    return flat(g + k.Geo.join(balls), 8, 0)


@item("asset_tag")
def asset_tag():
    """Riveted property plate."""
    g = k.slab(k.rect2(1.12, .74, .09, 5), .07, .018, seg=2, mat="steel")
    g += k.slab(k.rect2(.84, .58, .03, 3), .008, .002, seg=1, mat="label", back=False).at(0, -.07, 0)
    g += k.quad(.84, .13, "oxblood", 0, .225).at(0, -.0785, 0) + k.print_text("ASSET", .11, "bone").at(0, -.0795, .225)
    x = -.35
    for i, w in enumerate((.05, .02, .035, .02, .06, .02, .02, .05, .035, .02, .05, .02, .035)):
        g += k.quad(w, .20, "graphite", x + w / 2, .035).at(0, -.0785, 0)
        x += w + (.016 if i % 3 else .028)
    g += k.print_text("000001", .155, "graphite", "mono").at(0, -.0785, -.185)
    rivet = k.dome(.042, .03, 16, 4, "brass").stand("front")
    return show(g + rivet.at(.49, -.07, 0) + rivet.at(-.49, -.07, 0), 10, -10, -8)


@item("thick_manual")
def thick_manual():
    """A manual thicker than it is wide, full of page markers."""
    w, d, h = .74, .56, 1.0
    g = k.box(w - .05, d - .08, h - .06, .006, 1, "paper").at(-.01, 0, 0)
    g += k.Geo.join(k.box(.004, .010, h - .07, 0, 1, "sepia").at(w / 2 - .034, -.21 + i * .042, 0) for i in range(11))
    g += k.Geo.join(k.box(w, .045, h, .012, 2, "oxblood").at(0, s * (d / 2 - .02), 0) for s in (1, -1)) + k.box(.06, d, h, .02, 3, "oxblood").at(-w / 2 + .01, 0, 0)
    f = -d / 2 - .003
    g += k.slab(k.rect2(.54, .34, .02, 2, .03, .20), .010, .003, seg=1, mat="label", back=False).at(0, f, 0)
    g += k.print_text("900", .24, "graphite").at(.03, f - .011, .235) + k.quad(.40, .035, "graphite", .03, .085).at(0, f - .010, 0)
    g += k.slab(k.gear2(.13, 9, .22), .012, .003, seg=1, mat="brass", back=False).at(.03, f, -.24) + k.disc(.05, "oxblood", 18).at(.03, f - .013, -.24)
    tabs = (("orange", .34, -.12), ("teal", .14, .05), ("yellowed", -.08, -.04), ("teal", -.30, .13))
    g += k.Geo.join(k.box(.16, .02, .09, .006, 1, m).at(w / 2 + .03, y, z) for m, z, y in tabs)
    return show(g, -6, -2)


@item("cracked_hologram")
def cracked_hologram():
    """Foil authenticity seal, split across the middle."""
    g = k.slab(star(26, .52, .90), .05, .012, seg=2, mat="brass")
    shades = ("lavender", "frost", "teal", "steel", "lavender", "ice", "teal", "frost")
    n = 16
    for i in range(n):
        a, b = math.tau * i / n, math.tau * (i + 1) / n
        pts = [(.17 * math.cos(a), .17 * math.sin(a)), (.42 * math.cos(a), .42 * math.sin(a)), (.42 * math.cos((a + b) / 2), .42 * math.sin((a + b) / 2)),
               (.42 * math.cos(b), .42 * math.sin(b)), (.17 * math.cos(b), .17 * math.sin(b))]
        g += k.poly(pts, shades[i % 8], .054 + .002 * (i % 2))
    g += k.slab(k.circle2(.18, 28), .02, .006, seg=1, mat="bone", back=False).at(0, -.05, 0)
    g += k.poly([(-.10, .01), (-.055, .055), (-.02, .015), (.075, .11), (.115, .07), (-.02, -.075)][::-1], "teal", .073)
    crack = [(.30, .47), (.36, .43), (.17, .20), (.25, .10), (.02, .0), (.10, -.10), (-.14, -.24), (-.10, -.33), (-.30, -.47), (-.34, -.42), (-.19, -.31),
             (-.23, -.20), (-.02, -.08), (-.08, .03), (.13, .12), (.06, .20)]
    return show(g + k.slab(crack, .012, .002, seg=1, mat="toner", back=False).at(0, -.068, 0), 12, -12, -6)


@item("maintenance_contract")
def maintenance_contract():
    """Heavy paper, small print, enormous gold seal."""
    paper = k.box(.86, .02, 1.12, .004, 1, "paper").subdivide(3)
    curl = lambda c: np.stack([c[:, 0], c[:, 1] - .22 * np.clip((.42 - c[:, 2]) * -1.7, 0, 1) ** 2 * .5 - .10 * np.clip((-c[:, 2] - .30) * 2.2, 0, 1) ** 2, c[:, 2]], 1)  # noqa: E731
    g = paper + k.quad(.60, .085, "graphite", 0, .40, .0125)
    g += k.Geo.join(k.quad(q, .032, "putty_dark", -.33 + q / 2, .27 - i * .078, .0125) for i, q in enumerate((.66, .60, .66, .50, .64, .36, .30)))
    g += k.quad(.26, .02, "teal", -.20, -.40, .0125)
    ribbon = [(-.07, 0), (.07, 0), (.09, -.36), (.0, -.28), (-.05, -.36)]
    seal = k.slab(ribbon, .02, .004, mat="oxblood").ry(16).at(-.06, -.02, 0) + k.slab(ribbon, .02, .004, mat="oxblood").ry(-14).at(.07, -.03, 0)
    seal += k.slab(star(18, .22, .87), .05, .014, seg=2, mat="gold_pin").at(0, -.04, 0) + ring(.15, .125, .02, "brass").at(0, -.09, 0)
    seal += k.slab(star(5, .10, .42), .02, .005, seg=1, mat="oxblood", back=False).at(0, -.09, 0)
    return show(g.warp(curl) + seal.at(.20, -.05, -.26), 10, -10, 6)


@item("bottomless_paper")
def continuous_paper():
    """Fanfold: a stack that has just decided to stand up."""
    layers = [k.box(.96, .62, .014, .002, 1, "paper").rx(4 if i % 2 else -4).at(0, .06, .05 + i * .034) for i in range(8)]
    pts = [(0, .30, .32), (0, .37, .52), (0, .30, .84), (0, .06, 1.00), (0, -.18, .92), (0, -.30, .66), (0, -.40, .42), (0, -.58, .28)]
    side = lambda q: k.Geo.join(  # noqa: E731
        k.box(.026, .026, .026, .008, 1, "toner").at(x, p[1], p[2]) for p in q for x in (-.44, .44))
    path = k.curve_pts(pts, 7)
    g = k.sweep(k.rect2(.96, .014), path, "paper", up=(0, 0, 1))
    bars = []
    for i in range(3, len(path) - 2, 4):
        a, b = path[i], path[i + 2]
        n = (b - a).normalized().cross(k.Vector((1, 0, 0))).normalized()
        n = n if n.z > 0 or n.y < 0 else -n
        bars.append(k.sweep(k.rect2(.74, .004), [a + n * .012, path[i + 1] + n * .012, b + n * .012], "teal", up=tuple(n)))
    return show(k.Geo.join(layers) + g + k.Geo.join(bars) + side(path[2:-1:2]).at(0, -.006, .006), 0, 6)


@item("loyalty_card")
def loyalty_card():
    """Nine stamps and one empty circle."""
    g = k.slab(k.rect2(1.12, .76, .06, 5), .035, .010, seg=2, mat="bone") + k.slab(k.rect2(1.12, .17, (0, 0, .06, .06), 5, 0, .295), .006, .002, seg=1, mat="teal", back=False).at(0, -.035, 0)
    g += k.print_text("LOYALTY", .13, "bone").at(0, -.043, .295)
    for i in range(10):
        x, z = -.42 + (i % 5) * .21, .075 - (i // 5) * .235
        if i == 9:
            g += ring(.088, .070, .010, "graphite").at(x, -.034, z)
            continue
        stamp = k.slab(k.circle2(.090, 24), .014, .004, seg=1, mat="oxblood", back=False) + k.slab(star(5, .058, .45), .020, .003, seg=1, mat="bone", back=False)
        g += stamp.ry((i * 37) % 30 - 15).at(x, -.035, z)
    return show(g, 10, -12, -8)


@item("mail_order_catalogue")
def mail_order_catalogue():
    """Floppy catalogue, corner turned down, a grid of things you could own."""
    page = lambda m, x, y: k.box(.80, .022, 1.08, .006, 1, m).at(x, y, 0)  # noqa: E731
    g = page("paper", .03, .05) + page("bone", .015, .025)
    corner = [(-.40, -.54), (.22, -.54), (.40, -.36), (.40, .54), (-.40, .54)]
    f = -.030
    g += k.slab(corner, .024, .006, mat="yellowed").at(0, -.006, 0) + k.slab([(.22, -.54), (.40, -.36), (.235, -.375)], .045, .01, mat="bone").at(0, -.01, 0)
    g += k.quad(.80, .24, "oxblood", 0, .41).at(0, f, 0) + k.print_text("BUY!", .22, "bone").at(-.06, f - .001, .41)
    tiles = (("teal", -.20, .12), ("bone", .20, .12), ("bone", -.20, -.26), ("lavender", .14, -.24))
    for i, (m, x, z) in enumerate(tiles):
        w = .33 if i < 3 else .26
        g += k.slab(k.rect2(w, .32, .02, 2), .010, .003, seg=1, mat=m, back=False).at(x, f, z)
    toy = lambda geo, x, z: geo.at(x, f - .012, z)  # noqa: E731
    g += toy(k.slab(k.rect2(.21, .17, .02, 2), .05, .012, mat="putty") + k.quad(.15, .11, "led_amber", 0, 0, .052), -.20, .13)
    g += toy(k.slab(k.gear2(.12, 8, .25), .04, .01, [k.circle2(.04, 14)], 1, "graphite"), .20, .12)
    g += toy(k.torus(.10, .028, 24, 8, "orange").stand("front"), -.20, -.26) + toy(k.box(.12, .05, .20, .02, 2, "graphite"), .14, -.24)
    return show(g, 8, -8, -7)


@item("evaluation_copy")
def evaluation_copy():
    """Shrink-wrapped software with a banner nobody can remove."""
    w, d, h = .80, .34, 1.02
    g = k.box(w, d, h, .012, 2, "teal")
    f = -d / 2
    g += k.quad(.80, .20, "graphite", 0, .39).at(0, f, 0) + k.print_text("SUITE", .15, "bone").at(0, f - .001, .39)
    g += k.slab(k.rect2(.46, .34, .03, 3, 0, -.20), .012, .003, seg=1, mat="bone", back=False).at(0, f, 0) + k.quad(.46, .07, "graphite", 0, -.065).at(0, f - .012, 0)
    g += k.Geo.join(k.quad(.10, q, m, x, -.335 + q / 2).at(0, f - .012, 0) for x, q, m in ((-.13, .10, "teal"), (0, .16, "oxblood"), (.13, .21, "brass")))
    band = k.box(1.16, .02, .22, .004, 1, "orange") + k.print_text("EVALUATION", .145, "bone").at(0, -.011, 0)
    g += band.ry(-32).at(0, f - .022, .10)
    return show(g, 2, -4)


@item("confidential_bin")
def confidential_bin():
    """Locked grey cabinet, paper halfway in."""
    w, d, h = .72, .56, 1.0
    g = k.box(w, d, h, .03, 3, "putty_dark") + k.box(w + .06, d + .06, .08, .02, 2, "graphite").at(0, 0, h / 2) + k.box(w - .06, d - .06, .06, .01, 1, "graphite").at(0, 0, -h / 2 - .02)
    f = -d / 2
    g += k.slab(k.rect2(w - .12, .58, .03, 3, 0, -.16), .025, .008, seg=2, mat="putty", back=False).at(0, f, 0)
    g += k.slab(k.rect2(.56, .13, .03, 3, 0, .28), .03, .01, seg=2, mat="steel", back=False).at(0, f, 0) + k.quad(.48, .06, "toner", 0, .275).at(0, f - .031, 0)
    sheet = k.sweep(k.rect2(.38, .012), k.curve_pts([(0, f + .02, .275), (0, f - .12, .30), (0, f - .24, .24), (0, f - .29, .10)], 5), "paper", up=(0, 0, 1))
    g += sheet + padlock(.27, "brass").at(.12, f - .10, -.20) + k.box(.20, .03, .06, .01, 1, "steel").at(.12, f - .03, -.02)
    return show(g, 2, 0)


@item("packing_peanuts")
def packing_peanuts():
    """Carton, flaps up, foam everywhere."""
    w, d, h = .80, .60, .46
    walls = [k.box(w, .03, h, .004, 1, "card_stock").at(0, s * d / 2, h / 2) for s in (1, -1)] + [k.box(.03, d, h, .004, 1, "card_stock").at(s * w / 2, 0, h / 2) for s in (1, -1)]
    flaps = [k.box(w, .02, .24, .004, 1, "card_stock").at(0, 0, .12).rx(s * 128 if s > 0 else -40).at(0, -s * d / 2, h) for s in (1, -1)]
    flaps += [k.box(.02, d, .24, .004, 1, "card_stock").at(0, 0, .12).ry(s * 52).at(s * w / 2, 0, h) for s in (1, -1)]
    nut = k.tube([(-.11, 0, .035), (-.06, 0, -.03), (0, 0, 0), (.06, 0, .03), (.11, 0, -.035)], .056, 10, "bone", 4, size=lambda t: .78 + .34 * abs(math.cos(math.pi * t)))
    rng, out = np.random.default_rng(7), []
    for _ in range(26):
        x, y = rng.uniform(-.29, .29), rng.uniform(-.20, .20)
        out.append(nut.rot(rng.uniform(0, 360), rng.uniform(-60, 60), rng.uniform(0, 360)).at(x, y, h - .02 + .20 * (1 - (x / .4) ** 2) * (1 - (y / .3) ** 2) * rng.uniform(.4, 1.3)))
    loose = [nut.rot(80, 0, 20).at(-.24, -d / 2 - .13, .06), nut.rot(70, 20, 110).at(.22, -d / 2 - .16, .07), nut.rot(20, 40, 0).at(.10, -d / 2 - .05, .40)]
    tape = k.quad(w, .09, "yellowed", 0, .20).at(0, -d / 2 - .016, 0)
    return show(k.Geo.join(walls + flaps + out + loose) + tape + k.box(w, d, .02, 0, 1, "card_stock"), 2, 6)
