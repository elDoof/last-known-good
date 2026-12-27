"""Hardware: things that live on or around a desk."""
import math

import kit as k
from items.shapes import flat, handset, item, mug, note, ring, show

np = k.np


@item("rubber_feet")
def rubber_feet():
    """Hanging card with room for four. There are three."""
    card = k.slab(k.rect2(.88, 1.08, .06, 4), .04, .010, [k.circle2(.05, 18, 0, .45)], 2, "card_stock")
    card += k.slab(k.rect2(.88, .22, (0, 0, .06, .06), 4, 0, .43), .008, .003, [k.circle2(.05, 18, 0, .45)], 1, "teal", False).at(0, -.04, 0)
    foot = k.lathe([(.155, 0), (.165, .03), (.15, .10), (.115, .13), (0, .14)], 32, "rubber", sharp=60).stand("front")
    foot += k.disc(.045, "putty_dark", 16).at(0, -.139, 0)
    g = card + k.Geo.join(foot.at(x, -.04, z) for x, z in ((-.21, .10), (.21, .10), (-.21, -.30)))
    return show(g + ring(.165, .135, .010, "sepia").at(.21, -.04, -.30) + k.disc(.13, "label", 26).at(.21, -.041, -.30), 10, -8)


@item("dust_cover")
def dust_cover():
    """Fitted vinyl over a desktop computer: beige, oxblood piping, wavy hem, one lead creeping out."""
    def level(w, d, z, wave=0.0):
        pts = k.rect2(w, d, min(w, d) * .16, 7)
        return [(x * (1 + wave * math.sin(9 * math.atan2(y, x))), y * (1 + wave * math.sin(9 * math.atan2(y, x)))) for x, y in pts], (0, 0, z)

    levels = [(1.16, .90, 0, .035), (1.10, .84, .06, .02), (1.02, .76, .30, 0), (.98, .72, .345, 0), (.84, .62, .375, 0),
              (.79, .59, .45, 0), (.77, .57, .84, 0), (.73, .53, .90, 0), (.60, .42, .925, 0)]
    g = k.loft([level(*v) for v in levels], "putty", sharp=80)
    for w, d, z in ((1.02, .76, .325), (.785, .585, .865)):
        g += k.tube([(x, y, z) for x, y in k.rect2(w, d, min(w, d) * .16, 5)], .017, 8, "oxblood", 0, True)
    g += k.tube([(x, y, .015) for (x, y) in level(1.16, .90, 0, .035)[0]], .022, 8, "oxblood", 0, True)
    g += k.slab(k.rect2(.56, .32, .06, 4), .035, .016, seg=2, mat="putty_dark", back=False).at(0, -.285, .63)
    g += k.tube([(-.40, -.30, .03), (-.50, -.52, .03), (-.30, -.64, .03), (-.10, -.60, .03)], .024, 9, "graphite")
    return show(g, 4, 6)


@item("prickly_mouse_mat")
def prickly_mouse_mat():
    """Mouse mat, bristling, with the mouse parked in the middle of it."""
    g = k.slab(k.rect2(1.14, .96, .10, 5), .05, .014, seg=2, mat="teal").face("top")
    spike = k.cyl(.042, .19, 0, 10, "steel", r2=.003)
    spots = [(-.46 + i * .154, -.37 + j * .148) for i in range(7) for j in range(6)]
    g += k.Geo.join(spike.at(x, y, .045) for x, y in spots if (abs(x - .06) > .17 or abs(y - .02) > .27))
    g += k.mouse_body(.46, "bone").at(.06, .02, .05) + k.tube([(.06, .26, .12), (.08, .46, .18), (.30, .60, .12)], .020, 8, "graphite")
    return flat(g, 26, 0)


@item("gel_wrist_rest")
def gel_wrist_rest():
    """Long soft pillow of gel with two wrist dents in it."""
    pillow = k.box(1.16, .40, .24, .115, 6, "lavender").subdivide(8)
    dent = lambda c: np.stack([c[:, 0], c[:, 1], c[:, 2] - .13 * (c[:, 2] > 0) * sum(np.exp(-((c[:, 0] - x) / .15) ** 2) for x in (-.27, .27))], 1)  # noqa: E731
    g = k.slab(k.rect2(1.20, .46, .12, 6), .07, .02, seg=2, mat="graphite").face("top") + pillow.warp(dent).at(0, 0, .16)
    return flat(g, 30, -14)


@item("keycap_puller")
def keycap_puller():
    """Two wire loops with a grip, holding a key they have just pulled."""
    g = k.keycap("ESC", .62, ink="oxblood", h=.36)
    for s in (1, -1):
        path = [(s * .06, -.12, -.03), (s * .30, -.12, -.03), (s * .345, -.06, .04), (s * .33, 0, .22), (s * .22, 0, .52), (s * .13, 0, .74)]
        g += k.tube(path, .026, 9, "steel", 4) + k.tube([(p[0], -p[1] * 1, p[2]) for p in path], .026, 9, "steel", 4)
    grip = k.box(.46, .20, .30, .08, 4, "oxblood").at(0, 0, .86) + k.box(.30, .21, .035, .012, 2, "graphite").at(0, 0, .86)
    return show(g + grip, 2, 12)


@item("screen_wipes")
def screen_wipes():
    """Fat tub with one wipe standing up out of the lid."""
    g = k.lathe([(0, 0), (.33, 0), (.35, .03), (.35, .60), (.36, .61), (.36, .74), (.33, .78), (0, .79)], 40, ["teal"] * 4 + ["bone"] * 3, edge=(1, 5))
    g += k.torus(.13, .02, 24, 8, "teal").at(0, 0, .79)
    tissue = k.sweep(k.rect2(.34, .016), k.curve_pts([(0, 0, .74), (0, .03, .92), (0, -.06, 1.08), (0, -.24, 1.13)], 6), "paper", up=(0, -1, .001),
                     size=lambda t: (.42 + .62 * t, 1)).subdivide(1)
    g += tissue.warp(lambda c: np.stack([c[:, 0], c[:, 1] + .045 * np.sin(c[:, 0] * 22) * (c[:, 2] - .74) * 2, c[:, 2]], 1))
    g += k.cyl(.353, .40, .001, 40, "label").at(0, 0, .11)
    art = k.slab(k.rect2(.40, .29, .03, 3), .06, .01, seg=1, mat="graphite", back=False) + k.slab(k.rect2(.31, .20, .02, 3), .068, .006, seg=1, mat="teal", back=False)
    art += k.poly([(-.10, -.05), (-.05, -.05), (.05, .07), (.0, .07)], "bone", .070) + k.poly([(.0, -.05), (.02, -.05), (.12, .07), (.10, .07)], "bone", .070)
    return show(g + art.at(0, -.315, .32), 6, 6)


@item("canned_air")
def canned_air():
    """Aerosol with a long straw, blowing."""
    g = k.lathe([(0, 0), (.19, 0), (.205, .02), (.205, .70), (.17, .79), (.10, .83), (0, .83)], 34, ["steel", "steel", "bone", "steel", "steel", "steel"], edge=(1,))
    g += k.cyl(.208, .16, .002, 34, "oxblood").at(0, 0, .50) + k.cyl(.2085, .035, .001, 34, "oxblood").at(0, 0, .10)
    g += k.text("AIR", .17, .01, "graphite").at(0, -.206, .32).warp(lambda c: np.stack([c[:, 0], c[:, 1] + c[:, 0] ** 2 / .41, c[:, 2]], 1))
    g += k.box(.15, .15, .15, .03, 2, "graphite").at(0, 0, .90) + k.box(.24, .10, .05, .02, 2, "graphite").ry(-14).at(.12, 0, .97)
    g += k.tube([(-.06, 0, .93), (-.30, -.02, .95), (-.52, -.05, .98)], .022, 9, "orange")
    puff = k.blob([((-.66, -.07, 1.0), .075), ((-.76, -.08, 1.05), .09), ((-.77, -.08, .94), .08), ((-.88, -.09, 1.0), .10)], .025, "frost", 2)
    return show(g + puff, 4, -2)


@item("forgotten_mug")
def forgotten_mug():
    """A mug with a hill in it, and on the hill, a flag."""
    g = mug("bone", fill="tarp") + k.torus(.302, .016, 36, 8, "teal").at(0, 0, .48)
    hill = [((0, 0, .54), .21), ((-.13, -.06, .55), .15), ((.12, -.08, .55), .14), ((.05, .08, .62), .15), ((-.20, -.17, .50), .10), ((-.215, -.21, .40), .06), ((-.22, -.22, .33), .045)]
    g += k.lumpy(k.blob(hill, .026, "tarp", 2), .03, 11, 3)
    for x, y, z, r in ((-.17, -.12, .68, .075), (.17, -.12, .66, .055)):
        g += k.cyl(r * .35, .12, .002, 10, "bone").at(x, y, z - .10) + k.dome(r, r * .8, 18, 5, "yellowed").at(x, y, z)
    g += k.cyl(.013, .46, .002, 8, "steel").at(.05, .04, .72) + k.slab([(0, 0), (.27, -.075), (0, -.17)], .02, .004, mat="orange").at(.06, .05, 1.17)
    return flat(g, 0, 8)


@item("crumb_tray")
def crumb_tray():
    """Corner of a keyboard with a drawer in it. The drawer is full."""
    g = k.box(1.04, .62, .24, .04, 3, "putty").at(0, .16, .20)
    keys = k.Geo.join(k.keycap(None, .235, mat="keycap_dark" if (i, j) in ((3, 0), (0, 1)) else "keycap", h=.13).at(-.36 + i * .24, .28 - j * .24, .315) for i in range(4) for j in range(2))
    tray = k.box(.90, .50, .03, .008, 1, "teal").at(0, -.30, .10) + k.box(.94, .04, .15, .015, 2, "teal").at(0, -.55, .13)
    tray += k.Geo.join(k.box(.03, .50, .10, .008, 1, "teal").at(s * .44, -.30, .14) for s in (1, -1)) + k.box(.24, .05, .045, .015, 2, "bone").at(0, -.58, .14)
    rng = k.np.random.default_rng(4)
    bits = []
    for i in range(26):
        x, y, r = rng.uniform(-.38, .38), rng.uniform(-.49, -.20), rng.uniform(.028, .062)
        bits.append(k.lumpy(k.sphere(r, 8, 6, ("yellowed", "sepia", "yellowed", "rust")[i % 4]), r * .6, 1.4 / r, i).at(x, y, .13 + r * .5))
    return show(g + keys + tray + k.Geo.join(bits), 4, 16)


@item("hold_music")
def hold_music():
    """Telephone handset, off the hook, humming."""
    g = handset(1.10, "oxblood").ry(-34).at(-.06, 0, -.16)
    return show(g + note(.50, "brass").ry(8).at(-.36, -.02, .28), 8, -6)


@item("privacy_filter")
def privacy_filter():
    """Monitor with a dark panel hung over half of what it was saying."""
    g = k.crt(1.04, .86, .56, "putty", "screen_amber", vent=False)
    g += k.Geo.join(k.quad(q, .042, "oxblood", -.35 + q / 2, z, .045) for q, z in ((.28, .24), (.22, .14), (.28, .04), (.16, -.06)))
    panel = k.slab(k.rect2(.40, .64, .03, 3), .04, .010, mat="black_glass").at(.20, -.075, .07)
    hook = k.box(.08, .22, .035, .01, 1, "orange").at(0, -.02, .455) + k.box(.08, .035, .12, .01, 1, "orange").at(0, -.115, .40)
    foot = k.box(.56, .40, .07, .02, 2, "putty_dark").at(0, .26, -.52) + k.cyl(.16, .08, .01, 24, "graphite").at(0, .26, -.50)
    return show(g + panel + hook.at(.08, 0, 0) + hook.at(.32, 0, 0) + foot, 0, -2)


@item("refurbished_everything")
def refurbishers_kit():
    """A paint roller going over the rust. Good as new."""
    g = k.slab(k.rect2(1.02, 1.02, .06, 4), .09, .02, mat="rust")
    paint = [(-.40, -.40), (-.33, -.44), (-.24, -.36), (-.15, -.43), (-.07, -.34), (-.02, -.40), (.02, -.36), (.02, .22), (-.40, .22)]
    g += k.slab(k.round2(paint, .03, 3), .018, .008, seg=2, mat="bone", back=False).at(0, -.09, 0)
    roller = k.cyl(.115, .46, .02, 28, "bone").ry(90).at(-.42, -.21, .24) + k.cyl(.05, .50, .006, 16, "steel").ry(90).at(-.44, -.21, .24)
    arm = [(.06, -.21, .24), (.17, -.21, .24), (.20, -.21, .16), (.20, -.23, .02), (.06, -.25, -.06), (.06, -.26, -.18)]
    grip = k.lathe([(0, 0), (.045, 0), (.07, .05), (.055, .18), (.072, .30), (.05, .42), (0, .43)], 20, "orange").rx(6).at(.06, -.22, -.60)
    return show((g + roller + k.tube(arm, .026, 10, "steel", 3) + grip), 6, -8, 5)


@item("one_way_mirror")
def one_way_mirror():
    """Half of it shows you. Behind the other half somebody is looking."""
    g = k.slab(k.rect2(.92, 1.08, .06, 4), .12, .03, [k.rect2(.74, .90, .03, 3)], 3, "brass")
    g += k.poly([(-.37, -.45), (-.02, -.45), (.14, .45), (-.37, .45)], "frost", .045) + k.box(.76, .02, .92, 0, 1, "steel").at(0, -.02, 0)
    g += k.poly([(-.02, -.45), (.37, -.45), (.37, .45), (.14, .45)], "toner", .05)
    g += k.poly([(-.30, .02), (-.24, .02), (-.04, .34), (-.10, .34)], "led_white", .052) + k.poly([(-.31, -.14), (-.28, -.14), (.0, .30), (-.03, .30)], "led_white", .052)
    lid = [(-.075, .0), (-.03, -.045), (.04, -.045), (.075, .0), (.05, .04), (-.045, .025)]
    g += k.Geo.join(k.poly(lid if s < 0 else [(-x, z) for x, z in lid][::-1], "led_amber", .056).at(x, 0, .06) for x, s in ((.13, -1), (.29, 1)))
    g += k.Geo.join(k.disc(.022, "toner", 12, .058).at(x, 0, .05) for x in (.135, .285))
    return show(g + k.Geo.join(k.box(.10, .34, .07, .02, 2, "brass").at(s * .34, -.04, -.56) for s in (1, -1)), 4, -4)
