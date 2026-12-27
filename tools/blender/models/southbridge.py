"""THE SOUTHBRIDGE: a chipset golem who is also the bridge, the troll under it, and the toll booth."""
import math

import kit as k

SHOT = dict(az=22, el=6, lens=60)
DECK_R, DECK_Z, HALF, DEPTH = 5.2, 3.42, 2.15, 1.25


def deck_z(x):
    """Height of the road surface: a shallow arch."""
    return DECK_Z - (DECK_R - math.sqrt(DECK_R ** 2 - x * x))


def on_deck(g, x, y=0.0):
    """Stand something on the road at x, square to the slope."""
    return g.rot(y=math.degrees(math.asin(x / DECK_R))).at(x, y, deck_z(x))


def build():
    m = k.Model("southbridge", "boss")
    body = m.part("body", (0, .1, 1.75))
    body.add(_torso(), _deck(), _road_furniture(), _booth(), _undergrowth())
    _face(m)
    _barrier(m)
    _signal(m)
    _arms(m)
    _legs(m)
    m.marker("fx_cast", (0, -1.3, 2.4))
    m.marker("fx_hit", (0, -.9, 2.3))
    return m


# ---------------------------------------------------------------- torso and bridge
def _torso():
    """One very large flat-pack chip, pins folded round it like ribs."""
    g = k.box(1.95, .95, 1.55, .07, 3, "graphite", taper=(1.06, 1.0)).at(0, -.02, 2.42)
    pin = k.box(.10, .10, .035, 0, 1, "steel") + k.box(.035, .10, .17, 0, 1, "steel").at(.045, 0, -.075) + k.box(.12, .10, .03, 0, 1, "steel").at(.09, 0, -.16)
    for s in (0, 1):
        for y in (-.27, 0, .27):
            col = k.row(pin, 6, (0, 0, .235)).at(1.02, y, 2.40)
            g += col.mirror() if s else col
    g += k.box(1.45, .75, .22, .04, 2, "dark_steel").at(0, 0, 1.60)
    g += k.row(k.capacitor(.105, .30, "graphite", seg=16), 3, (.30, 0, 0)).rot(x=180).at(-.35, -.20, 1.54) + k.capacitor(.105, .30, "oxblood", bulge=.8, seg=16).rot(x=180).at(.55, -.20, 1.54)
    g += k.disc(.07, "black_glass", 18).at(-.80, -.497, 1.80)
    g += k.print_text("SB-82  REV C", .10, "label", "mono").at(.30, -.498, 1.79)
    g += k.vents(.5, .5, 7, "graphite").face("back").at(0, .455, 2.5) + k.label(.5, .3, "PROPERTY OF", lines=3, bar="teal", seed=5).face("back").at(.55, .458, 2.0)
    # bodged repairs, notices and the ledger of unpaid tolls
    g += k.pcb(.62, .42, .02, "pcb_green", seed=21, traces=10, parts=5, back=False).face("left").at(1.0, -.02, 2.92).at(-.012, 0, 0)
    g += k.label(.34, .22, "EXACT CHANGE", bar="oxblood", lines=2, seed=2).rot(y=5).at(-.52, -.499, 1.84)
    g += k.tape_strip(.16, .05, "yellowed", 2).rot(y=-30).at(-.67, -.503, 1.94) + k.label(.20, .13, "LANE CLOSED", lines=1, seed=7, ink="oxblood").rot(y=-9).at(.80, -.499, 2.03)
    g += k.bundle((-.80, .30, 1.62), (.70, .32, 1.62), ("oxblood", "yellowed", "graphite", "teal"), .02, .10, .32, seed=4)
    return g + k.screws(1.78, 1.42, .032, "steel", "slot", skip=(3,)).at(0, -.495, 2.42)


def _arch(y0, y1, z0, z1, mat, n=22, x0=-HALF, x1=HALF):
    """Slab following the road curve between two depths and two heights below the surface."""
    prof = [(y0, z0), (y1, z0), (y1, z1), (y0, z1)]
    path = [(x0 + (x1 - x0) * i / n, 0, 0) for i in range(n + 1)]
    path = [(x, 0, deck_z(x)) for x, _, _ in path]
    return k.sweep([(-y, z) for y, z in prof], path, mat, up=(0, 0, 1), sharp=30)


def _deck():
    """Motherboard roadway on an arch of old keycaps."""
    d = DEPTH / 2
    g = _arch(-d, d, -.05, .0, "pcb_green") + _arch(-d + .06, d - .06, -.30, -.05, "putty_dark")
    legends = "TOLLAHEADPAYNOWNOEXIT"
    n = len(legends)
    for side in (-1, 1):
        for i in range(n):
            x = (-HALF + .12) + (2 * HALF - .24) * i / (n - 1)
            face = k.keycap(legends[i], .185, mat=("keycap", "keycap", "keycap_dark", "yellowed", "keycap")[(i * 7 + side) % 5], h=.12)
            face = face.rx(90) if side < 0 else face.rx(90).rz(180)
            tilt = math.degrees(math.asin(x / DECK_R))
            jig = ((i * 37) % 7 - 3) * .006
            if (i, side) in ((15, -1), (4, 1)):
                continue  # somebody took this one home
            g += face.at(0, side * (d - .065), -.175 + jig).rot(y=tilt + jig * 200).at(x, 0, deck_z(x))
    lane = k.quad(.20, .035, "label").face("top")
    g += k.Geo.join(on_deck(lane, x) for x in [-1.9 + i * .36 for i in range(11)])
    for y in (-d + .10, d - .10):
        for i in range(12):
            g += on_deck(k.quad(.36, .02, "gold_pin").face("top"), -1.93 + i * .352, y)
    for s in (-1, 1):  # torn ends of the board
        for j in range(5):
            y = -d + .13 + j * .245
            x = s * (HALF + .03 + (.05, .13, .02, .10, .06)[j])
            g += on_deck(k.box(.22, .235, .045, .008, 1, "pcb_green"), s * (HALF - .06) + (x - s * HALF) * .5, y).at(0, 0, -.026)
    return g


def _road_furniture():
    """Pin-header railings, lamp standards, expansion-slot kerbs, one abandoned heatsink."""
    d, g = DEPTH / 2, k.Geo()
    for y in (-d + .045, d - .045):
        for i in range(18):
            x = -2.0 + i * 4.0 / 17
            if (i, y < 0) in ((3, True), (4, True), (12, False)):
                continue
            g += on_deck(k.box(.035, .035, .20, .006, 1, "gold_pin", taper=(.7, .7)).at(0, 0, .10), x, y)
        rail = [(x, y, deck_z(x) + .17) for x in [-2.0 + i * 4.0 / 14 for i in range(15)]]
        g += k.tube(rail if y > 0 else rail[4:], .016, 6, "copper", 0)
    g += k.tube([(-1.42, -d + .045, deck_z(-1.2) + .15), (-1.52, -d - .06, 3.12), (-1.50, -d - .16, 2.90)], .016, 6, "copper", 4)
    g += on_deck(k.slot(.62, .07, .09, "graphite"), -.45, .36) + on_deck(k.slot(.62, .07, .09, "bone"), -.45, .20)
    g += on_deck(k.ram_stick(.56, .24, 7, label_text="16 MB").rz(180).rot(x=-7), -.45, .37)
    g += on_deck(k.heatsink(.42, .42, .26, 7, "steel").rz(20), -1.35, .08)
    for x, y, r, sd in ((-1.62, .40, .10, 1), (-1.05, -.40, .07, 2), (.62, .42, .09, 3), (1.75, .35, .11, 4)):  # dust drifts
        g += on_deck(k.lumpy(k.dome(r, r * .6, 12, 4, "dust"), r * .5, 9, sd), x, y)
    g += on_deck(k.floppy(.22, "oxblood").face("top").rz(33), -.95, -.18) + on_deck(k.floppy(.22, "teal").face("top").rz(-20), -.80, -.28)
    g += on_deck(k.coil(.12, .045, 12), .25, .33) + on_deck(k.crystal(.2), .20, -.30).at(0, 0, .0)
    return g


def _booth():
    """Toll booth. The light is on. Nobody has been in it for years."""
    w, d, h = .52, .50, .66
    b = k.box(w, d, .24, .02, 2, "putty").at(0, 0, .12)
    b += k.box(w * .84, d * .84, .32, 0, 1, "led_amber").at(0, 0, .40)
    for x in (-1, 1):
        for y in (-1, 1):
            b += k.box(.05, .05, .36, .008, 1, "putty").at(x * (w / 2 - .025), y * (d / 2 - .025), .41)
    b += k.box(.02, d * .9, .33, 0, 1, "putty_dark").at(0, 0, .40) + k.box(w * .9, .02, .02, 0, 1, "putty_dark").at(0, -d * .42, .47)
    b += k.box(.10, .02, .15, .02, 1, "graphite").at(-.11, -d * .425, .315) + k.sphere(.05, 12, 7, "graphite").at(-.11, -d * .425, .42)
    roof = k.box(w * 1.28, d * 1.28, .09, .02, 2, "oxblood", taper=(.82, .82)).at(0, 0, h - .02)
    b += roof + k.antenna(.34, .010).at(.17, .12, h) + k.box(w * 1.12, .025, .13, .01, 1, "graphite").at(0, -d * .60, h + .07)
    b += k.text("TOLL", .115, .006, "label").at(0, -d * .60 - .0125, h + .07) + k.box(.03, .03, .05, 0, 1, "graphite").at(.2, -d * .55, h + .01).both()
    b += k.label(.24, .14, "CARDS ONLY", bar="orange", lines=1, seed=1).at(.10, -d / 2, .13)
    return on_deck(b.scale(1.12), 1.18, -.12)


def _undergrowth():
    """Cables hang under the arch like ivy. The dust has been there longest."""
    g, d = k.Geo(), DEPTH / 2
    for i, (a, b, s, c, y) in enumerate(((-2.0, -1.15, .34, "graphite", -.42), (-1.8, -1.2, .20, "oxblood", -.50), (1.15, 1.95, .36, "graphite", -.45),
                                         (1.25, 1.75, .20, "yellowed", -.52), (-1.9, -1.1, .45, "teal", .30), (1.2, 2.0, .40, "graphite", .36))):
        g += k.cable((a, y, deck_z(a) - .28), (b, y + .04, deck_z(b) - .28), .022, s, mat=c, seg=6, n=9)
    for x, l, c in ((-1.62, .55, "graphite"), (1.52, .42, "oxblood"), (1.66, .62, "graphite")):
        z = deck_z(x) - .28
        g += k.tube([(x, -.3, z), (x + .03, -.32, z - l * .6), (x - .02, -.30, z - l)], .018, 6, c, 3) + k.plug(.04, .12).at(x - .02, -.30, z - l - .12)
    g += k.ribbon([(-1.05, -.56, 3.05), (-1.18, -.66, 2.6), (-1.02, -.62, 2.2), (-1.12, -.58, 1.9)], .24, 9, up=(0, -1, 0), sub=4)
    return g


# ---------------------------------------------------------------- face
def _face(m):
    """Price display for a brow, two square lamps, and a mouth that takes cards."""
    b, y = m.parts["body"], -.495
    b.add(k.slab(k.rect2(1.62, 1.02, .07, 3), .06, .02, mat="dark_steel", back=False).at(0, y, 2.52))
    b.add(k.slab(k.rect2(1.50, .90, .05, 3), .012, .004, mat="black_glass", back=False).at(0, y - .06, 2.52), k.screws(1.52, .92, .028, "steel", "hex", skip=(1,)).at(0, y - .06, 2.52))
    brow = k.slab([(-.90, -.05), (-.30, -.13), (0, -.10), (.30, -.13), (.90, -.05), (.84, .20), (-.84, .20)], .26, .04, mat="putty")
    b.add(brow.at(0, y - .02, 2.99), k.hazard(1.50, .055).at(0, y - .285, 3.135))
    b.add(k.sevenseg("003", .19, "led_red").at(0, y - .28, 3.0), k.print_text("PER CARD", .055, "graphite").at(.56, y - .28, 3.0), k.print_text("TOLL", .055, "graphite").at(-.50, y - .28, 3.0))
    for name, x, w, h in (("eye_L", .40, .34, .19), ("eye_R", -.40, .34, .19)):
        at = (x, y - .07, 2.70)
        s = 1 if x > 0 else -1
        lamp = k.slab([(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2 if s > 0 else h * .14), (-w / 2, h * .14 if s > 0 else h / 2)], .03, .008, mat="led_amber", back=False)
        lamp += k.Geo.join(k.quad(w, .012, "graphite", 0, z, .0315) for z in (-.045, .0))
        m.part(name, at, "body").add(lamp.at(*at))
    jz = 2.27
    b.add(k.slab(k.rect2(1.10, .30, .04, 3), .07, .02, [k.rect2(.94, .13, .03, 3)], mat="orange", back=False).at(0, y - .07, jz), k.quad(.96, .15, "black_glass", 0, jz).at(0, y - .074, 0))
    b.add(k.print_text("INSERT CARD", .062, "paper").at(0, y - .1405, jz + .105), k.Geo.join(k.poly([(-.03, .02), (.0, -.02), (.03, .02)], "paper").at(x, y - .1405, jz + .105) for x in (-.40, .40)))
    j = m.part("jaw", (0, y - .05, jz - .06), "body")
    lower = k.box(1.02, .30, .10, .025, 2, "putty_dark").at(0, y - .17, jz - .13) + k.teeth(.86, 7, .10, .05, "keycap", .3, 4).at(0, y - .27, jz - .085)
    j.add(lower, k.box(.5, .02, .03, .005, 1, "graphite").at(0, y - .33, jz - .13))
    card = k.slab(k.rect2(.36, .50, .03, 3), .014, .004, mat="card_stock") + k.slab(k.rect2(.30, .20, .01, 1, 0, .11), .003, 0, mat="teal", back=False).at(0, -.014, 0) + k.quad(.30, .16, "paper", 0, -.12, .0155)
    b.add(card.rot(x=62, z=8, y=6).at(.12, y - .20, jz - .005))


def _barrier(m):
    """Striped barrier arm across the road. It lifts when the player pays."""
    x, y = .80, -.42
    z = deck_z(x)
    m.parts["body"].add(on_deck(k.box(.16, .18, .34, .02, 2, "graphite").at(0, 0, .17) + k.led(.026, "led_red").at(0, -.09, .26), x, y))
    p = m.part("prop_barrier", (x, y - .10, z + .27), "body")
    pole = k.Geo.join(k.box(.20, .045, .075, .008, 1, ("orange", "bone")[i % 2]).at(-.10 - i * .195, 0, 0) for i in range(9))
    pole += k.box(.26, .10, .16, .02, 2, "dark_steel").at(.12, 0, 0) + k.bolt(.035, .03).at(0, -.03, 0)
    pole += k.slab(k.circle2(.10, 8, 0, 0, 22.5), .02, .004, mat="oxblood").at(-1.0, -.03, 0) + k.quad(.11, .028, "paper", -1.0, 0, .052)
    p.add(pole.rot(y=9).at(x, y - .10, z + .27))


def _signal(m):
    """Traffic lamp. Green has been missing for some time."""
    x, y = -1.88, -.30
    m.parts["body"].add(on_deck(k.cyl(.03, .55, .004, 10, "dark_steel") + k.cyl(.07, .04, .01, 14, "dark_steel"), x, y))
    at = (x - .19, y, deck_z(x) + .72)
    g = k.box(.20, .15, .50, .03, 2, "graphite").at(0, 0, 0)
    for z, mat in ((.15, "led_red"), (0, "oxblood"), (-.15, "black_glass")):
        g += k.dome(.056, .03, 14, 3, mat, base=False).stand("front").at(0, -.075, z) + k.lathe([(.068, 0), (.068, .07)], 12, "graphite", arc=180, sharp=80).stand("front").at(0, -.07, z)
    m.part("lamp_signal", at, "body").add(g.rot(y=-12).at(*at))


# ---------------------------------------------------------------- limbs
def _arms(m):
    """Bridge piers that double as arms. Knuckles on the ground, permanently on duty."""
    for name, s in (("arm_L", 1), ("arm_R", -1)):
        x = s * 1.92
        sh = (x, 0, deck_z(1.92) - .28)
        a = m.part(name, sh, "body")
        g = k.joint(.24, .74, "dark_steel", "brass", axis="y").at(x, 0, sh[2] - .10)
        up = k.heatsink(.66, .70, .52, 8, "steel", base=.22).stand("left" if s > 0 else "right")
        g += up.at(x - s * .22, 0, 2.22) + k.box(.40, .60, .95, .05, 2, "graphite", taper=(.9, .9)).at(x - s * .10, 0, 2.28)
        el = (x + s * .16, -.10, 1.62)
        g += k.joint(.23, .66, "copper", "steel", axis="y").at(*el)
        fore = k.box(.60, .64, .80, .06, 3, "putty" if s > 0 else "yellowed", taper=(.80, .84)).at(el[0] + s * .03, -.16, 1.02)
        fore += k.vents(.30, .34, 6, "putty" if s > 0 else "yellowed").at(el[0] + s * .03, -.462, 1.06)
        fore += k.hazard(.50, .09).at(el[0] + s * .03, -.482, .70)
        fore += k.label(.30, .20, "PIER 2" if s < 0 else "PIER 1", bar="teal", lines=2, seed=3 + s).face("left" if s > 0 else "right").at(el[0] + s * .305, -.10, 1.05)
        g += fore + _fist(s).at(el[0] + s * .04, -.22, 0)
        for dy in (-.1, .1):
            g += k.cable((x + s * .10, dy, 2.62), (el[0] + s * .16, dy - .1, 1.40), .026, a_dir=(s * .55, 0, -.1), b_dir=(s * .45, 0, .2), mat=("oxblood", "graphite")[dy > 0], seg=7, n=9)
        a.add(g)


def _fist(s):
    """Knuckles made of four-bay drive caddies, flat on the floor."""
    g = k.box(.74, .66, .34, .06, 2, "graphite", taper=(.9, .9)).at(0, .02, .42)
    for i in range(3):
        x = (i - 1) * .245
        f = k.box(.225, .34, .34, .045, 2, "dark_steel").at(x, -.30, .34) + k.box(.215, .30, .24, .04, 2, "graphite").at(x, -.24, .125)
        g += f + k.bolt(.035, .02, "brass").at(x, -.47, .36)
    thumb = k.box(.20, .30, .22, .04, 2, "dark_steel").rot(z=s * -24).at(-s * .42, -.12, .26)
    return g + thumb


def _legs(m):
    for name, s in (("leg_L", 1), ("leg_R", -1)):
        hip = (s * .48, .08, 1.50)
        g = k.joint(.20, .5, "dark_steel", "brass", axis="y").at(*hip)
        g += k.box(.46, .50, .62, .05, 2, "graphite", taper=(1.05, 1.05)).at(s * .52, .04, 1.12) + k.joint(.17, .52, "copper", "steel").at(s * .54, -.02, .80)
        g += k.box(.50, .52, .55, .05, 2, "putty_dark", taper=(.84, .84)).at(s * .56, .02, .46) + k.vents(.26, .22, 5, "putty_dark").at(s * .56, -.235, .48)
        g += k.box(.66, .84, .20, .05, 2, "dark_steel", taper=(.86, .8), shift=(0, .05)).at(s * .58, -.10, .12) + k.box(.70, .88, .06, .015, 1, "rubber").at(s * .58, -.10, .03)
        g += k.row(k.box(.14, .10, .14, .025, 1, "gold_pin"), 4, (.165, 0, 0)).at(s * .58, -.54, .08)
        m.part(name, hip).add(g)
