"""Starting hardware of the six characters, and the three event items."""
import math

import kit as k
from items.shapes import drop, flat, item, mug, show, steam


@item("starter_redline")
def missing_side_panel():
    """Tower lying open to the camera: board, big fan and wiring on show, drive bays on the right."""
    w, d, h = .94, .46, .94
    g = k.slab(k.rect2(w, h, .05, 3), d, .02, [k.rect2(w - .14, h - .14, .03, 3)], 2, "putty").at(0, d / 2, 0)
    g += k.box(w - .06, .03, h - .06, .004, 1, "dark_steel").at(0, d / 2 - .03, 0)
    g += k.slab(k.rect2(.72, .72, .01, 1), .03, .004, mat="pcb_green").at(0, d / 2 - .05, 0)
    inside = d / 2 - .08
    g += k.fan(.44, .14, 7, "graphite", "orange", thick=.014).at(-.13, inside, .12)
    g += k.Geo.join(k.box(.045, .12, .30, .006, 1, m).at(.20 + i * .075, inside - .06, .16) for i, m in enumerate(("teal", "teal")))
    g += k.box(.30, .16, .15, .01, 2, "steel").at(.17, inside - .08, -.24)
    g += k.tube([(.03, inside - .12, -.24), (-.10, inside - .24, -.26), (-.24, inside - .20, -.20), (-.28, inside - .06, -.08)], .026, 9, "oxblood")
    g += k.tube([(.03, inside - .10, -.20), (-.06, inside - .16, -.17), (-.18, inside - .14, -.15), (-.20, inside - .02, -.12)], .022, 9, "yellowed")
    front = k.Geo.join(k.box(.32, .03, .12, .01, 1, "putty_dark").at(0, 0, z) for z in (.32, .17)) + k.led(.026, "led_amber").at(.10, 0, -.10)
    return show(g + front.face("left").at(w / 2, 0, 0), -4, -4)


@item("starter_spool")
def cleaning_cartridge():
    """Fat data cartridge: tape window at the bottom, big droplet on the label."""
    g = k.slab(k.round2([(-.5, -.42), (.5, -.42), (.5, .34), (.42, .42), (-.42, .42), (-.5, .34)], .03, 3), .26, .03, seg=3, mat="teal")
    g += k.slab(k.rect2(.80, .50, .04, 3, 0, .10), .014, .004, seg=1, mat="label", back=False).at(0, -.26, 0)
    g += k.slab(k.rect2(.80, .10, (0, 0, .04, .04), 3, 0, .30), .018, .004, seg=1, mat="oxblood", back=False).at(0, -.26, 0)
    g += drop(.125, "teal").scale(1, .5, 1).at(-.20, -.285, .02)
    g += k.print_text("CLEAN", .13, "graphite").at(.135, -.275, .10) + k.Geo.join(k.quad(.36, .022, "graphite").at(.135, -.274, z) for z in (.0, -.06))
    g += k.slab(k.rect2(.56, .13, .06, 5, 0, -.29), .012, .003, seg=1, mat="black_glass", back=False).at(0, -.26, 0)
    g += k.Geo.join(k.cyl(.052, .02, .004, 18, "bone").stand("front").at(x, -.268, -.29) for x in (-.16, .16))
    grip = k.Geo.join(k.box(.02, .05, .30, .008, 1, "bone").at(.50, y, 0) for y in (-.06, 0, .06))
    return show(g.at(0, .13, 0) + grip, 6, -8)


def _check(nx=7, nz=10, w=.92, l=1.5):
    """Checked cloth in the front plane, hem down, as separate squares that share edges."""
    out = []
    for i in range(nx):
        for j in range(nz):
            m = "teal" if (i + j) % 2 else "bone"
            x, z = (i + .5) / nx * w - w / 2, (j + .5) / nz * l
            out.append(k.box(w / nx, .035, l / nz, 0, 1, m).at(x, 0, z))
    return k.Geo.join(out).subdivide(2)


@item("starter_mildew")
def damp_cloth():
    """Checked cloth folded over a rail that is not there, dripping."""
    top, r = .74, .07

    def drape(c):
        out = c.copy()
        s, y = c[:, 2], c[:, 1]
        fold = .055 * (1 - s / .80).clip(0, 1)
        front = s < top
        wave = fold * k.np.sin(c[:, 0] * 15 + s * 2)
        out[:, 1] = -r + y + wave
        out[:, 2] = s
        a = ((s - top) / r).clip(0, math.pi)
        over = ~front
        out[over, 1] = -(r - y[over]) * k.np.cos(a[over])
        out[over, 2] = top + (r - y[over]) * k.np.sin(a[over])
        back = s > top + math.pi * r
        out[back, 1] = r - y[back] * 1.0 + .03 * k.np.sin(c[back, 0] * 11)
        out[back, 2] = top - (s[back] - top - math.pi * r)
        return out

    g = _check().warp(drape)
    drips = drop(.055, "teal").at(-.26, -.10, -.13) + drop(.042, "teal").at(.12, -.10, -.09) + drop(.06, "teal").at(.33, -.10, -.21)
    return show(g + drips, 4, -4)


@item("starter_solder")
def tackle_box():
    """Cantilever tackle box, wide open: two stepped trays full of parts, lid folded back."""
    g = k.box(1.0, .54, .30, .03, 3, "oxblood").at(0, 0, .15)
    g += k.box(1.0, .06, .40, .03, 2, "oxblood").rx(-22).at(0, .36, .50) + k.box(.80, .02, .26, .006, 1, "label").rx(-22).at(0, .32, .49)
    mats = (("brass", "orange", "steel", "teal"), ("copper", "bone", "teal", "brass"))
    for t, (y, z) in enumerate(((-.24, .38), (.05, .52))):
        g += k.box(1.0, .32, .025, .006, 1, "steel").at(0, y, z)
        walls = [k.box(1.0, .025, .13, .006, 1, "oxblood").at(0, y + s * .15, z + .06) for s in (1, -1)]
        walls += [k.box(.025, .30, .13, .006, 1, "oxblood").at(x, y, z + .06) for x in (-.49, -.245, 0, .245, .49)]
        g += k.Geo.join(walls)
        for i, m in enumerate(mats[t]):
            x = -.3675 + i * .245
            g += k.Geo.join(k.capsule(.036, .15, 10, 2, m).ry(90).rz(a).at(x + dx, y + dy, z + .06 + dz)
                            for dx, dy, dz, a in ((-.05, -.06, 0, 20), (.09, .02, .0, -35), (.0, .06, .05, 80), (.05, -.05, .055, 5)))
    g += k.Geo.join(k.box(.03, .05, .34, .006, 1, "steel").rx(-28).at(s * .515, .02, .36) for s in (1, -1))
    g += k.box(.16, .04, .12, .01, 2, "brass").at(0, -.28, .22)
    return show(g, 6, 8)


@item("starter_afterimage")
def degaussing_coil():
    """Ring coil on a pistol grip with a push button and a mains lead."""
    g = k.torus(.40, .085, 44, 14, "lavender").stand("front").at(0, 0, .30)
    wrap = k.torus(.40, .092, 5, 14, "graphite", 16).stand("front")
    g += k.Geo.join(wrap.ry(a).at(0, 0, .30) for a in (20, 80, 140, 200, 320))
    g += k.box(.17, .15, .40, .05, 3, "graphite").at(0, 0, -.32) + k.box(.24, .19, .14, .04, 3, "graphite").at(0, 0, -.13)
    g += k.cyl(.05, .04, .012, 18, "orange").stand("front").at(0, -.07, -.27)
    g += k.tube([(0, 0, -.50), (.02, 0, -.62), (.16, 0, -.66), (.34, -.02, -.56), (.50, -.02, -.60)], .034, 10, "rubber")
    arc = [k.torus(r, .022, 12, 8, "led_white", 50).rz(-25).stand("front").at(.0, -.02, .30) for r in (.13, .24)]
    return show(g + k.Geo.join(arc), 4, -6)


@item("starter_rev0")
def bodge_wire():
    """One fat teal wire jumping across a scrap of board."""
    g = k.slab(k.round2([(-.52, -.30), (.52, -.30), (.52, .22), (.36, .30), (-.52, .30)], .03, 3), .07, .012, mat="pcb_green").face("top").at(0, 0, 0)
    top = .072
    for x, y in ((-.36, .0), (.36, .0)):
        g += k.cyl(.12, .012, .004, 24, "gold_pin").at(x, y, top) + k.lathe([(.10, 0), (.075, .05), (.045, .12), (0, .15)], 20, "steel").at(x, y, top + .01)
    g += k.Geo.join(k.box(a, b, .008, 0, 1, "copper").at(x, y, top) for x, y, a, b in
                    ((-.36, -.16, .035, .20), (-.20, -.25, .35, .035), (.36, .14, .035, .18), (.24, .22, .25, .035)))
    g += k.box(.24, .16, .07, .012, 1, "graphite").at(.03, .10, top + .035)
    g += k.tube([(-.36, 0, .16), (-.36, 0, .30), (-.24, -.04, .56), (.02, -.08, .68), (.26, -.05, .54), (.36, 0, .30), (.36, 0, .16)], .062, 14, "teal", 6)
    return show(g, 0, 12)


# ---------------------------------------------------------------- events
@item("visitor_badge")
def visitor_badge():
    """Clip-on pass: teal header, blank face, big V."""
    g = k.slab(k.rect2(.76, .98, .07, 5), .045, .012, [k.rect2(.20, .05, .024, 4, 0, .42)], 2, "bone")
    g += k.slab(k.rect2(.76, .20, 0, 1, 0, .24), .010, .002, seg=1, mat="oxblood", back=False).at(0, -.045, 0)
    g += k.print_text("VISITOR", .155, "bone").at(0, -.058, .24)
    g += k.slab(k.rect2(.34, .36, .03, 3, -.14, -.12), .010, .002, seg=1, mat="teal", back=False).at(0, -.045, 0)
    g += k.poly(k.circle2(.075, 18, -.14, -.07), "bone", .058) + k.poly([(-.27, -.29), (-.01, -.29), (-.04, -.19), (-.10, -.16), (-.18, -.16), (-.24, -.19)], "bone", .058)
    g += k.Geo.join(k.quad(q, .035, "graphite", .20, z, .048) for q, z in ((.22, .0), (.22, -.08), (.16, -.16)))
    g += k.barcode(.62, .10, 3).at(0, -.048, -.40)
    g += k.slab(k.rect2(.13, .22, .03, 3), .02, .005, mat="steel").at(0, -.04, .50) + k.box(.20, .10, .13, .02, 2, "steel").at(0, -.02, .62)
    g += k.cyl(.045, .24, .008, 14, "dark_steel").ry(90).at(-.12, -.05, .60)
    return show(g, 10, -6, -7)


@item("taped_photo")
def taped_photo():
    """Snapshot: four people, one waving, a very large sun."""
    g = k.slab(k.rect2(1.0, .84, .015, 2), .02, .005, mat="paper")
    f = -.0205
    g += k.quad(.86, .70, "teal", 0, 0).at(0, f, 0) + k.quad(.86, .20, "sepia", 0, -.25, .0016).at(0, f, 0)
    g += k.poly(k.circle2(.125, 28, .26, .20), "led_amber", .002).at(0, f, 0)
    for i, (x, h, m) in enumerate(((-.31, .30, "graphite"), (-.12, .36, "oxblood"), (.07, .27, "graphite"), (.27, .33, "bone"))):
        body = k.slab(k.round2([(-.075, 0), (.075, 0), (.06, h * .62), (-.06, h * .62)], .03, 3), .018, .005, seg=1, mat=m, back=False)
        body += k.slab(k.circle2(.062, 18, 0, h * .62 + .065), .018, .005, seg=1, mat="bone" if m != "bone" else "sepia", back=False)
        if i == 1:
            body += k.slab(k.rect2(.045, .22, .02, 2), .018, .005, seg=1, mat=m, back=False).ry(28).at(.115, 0, h * .78)
        g += body.at(x, f, -.31)
    tape = k.slab(k.rect2(.42, .15, .004, 1), .012, .002, mat="yellowed").ry(-4)
    return show(g.ry(-6) + tape.at(0, -.03, .42), 10, -8)


@item("still_warm_mug")
def still_warm_mug():
    g = mug("oxblood", fill="toner") + k.torus(.302, .016, 36, 8, "bone").at(0, 0, .12)
    return flat(g + steam(.46).at(0, 0, .64), 0, 14)
