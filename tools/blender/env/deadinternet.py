"""THE DEAD INTERNET: a ghost town whose houses are web pages. Nobody has visited since the counter stopped."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import envkit as e  # noqa: E402
import envparts as p  # noqa: E402
import kit as k  # noqa: E402


def cross(s, mat="oxblood", lift=.05):
    return p.q(s, s * .16, mat, lift=lift).ry(45) + p.q(s, s * .16, mat, lift=lift).ry(-45)


def missing_image(w, h, x, z, y):
    """The little torn picture that stands where a picture used to be."""
    g = p.q(w, h, "bone", x, z, y, .03) + p.q(w, .05, "graphite", x, z + h / 2, y, .035) + p.q(.05, h, "graphite", x - w / 2, z, y, .035)
    g += k.poly([(-.3, -.22), (.3, -.22), (.08, .14)], "teal", .045).at(x - w * .26, y, z + h * .22) + k.disc(.08, "yellowed", 8, .045).at(x - w * .26 + .2, y, z + h * .22 + .18)
    return g + cross(.34).at(x + w * .2, y, z + h * .22)


def lines(w, n, x, z, y, seed=0, mat="graphite", step=.2):
    r = e.random.Random(seed)
    return k.Geo.join(p.q(lw, .07, mat, x - w / 2 + lw / 2, z - i * step, y, .03) for i, lw in enumerate(w * r.uniform(.55, 1) for _ in range(n)))


def page(w=5.0, h=4.2, bar="lavender", body="paper", content="text", title="Untitled", seed=0, hollow=False):
    """A browser window as a house front, propped up from behind like a film set."""
    y = -.11
    g = p.block(w, .2, .5, "putty", z=h - .5, r=.02) + p.q(w * .97, .36, bar, 0, h - .25, y)
    if title:
        g += k.print_text(title, .25, "paper", align="LEFT", lift=.035).at(-w * .46, y, h - .26)
    for i in range(3):
        g += p.block(.27, .1, .27, "putty", x=w * .45 - i * .32, y=y - .02, z=h - .385)
    g += cross(.2, "graphite", .08).at(w * .45, y, h - .25)
    if hollow:  # only the frame is left
        g += p.block(.16, .2, h - .5, "putty", x=-w / 2 + .08) + p.block(.16, .2, h - .5, "putty", x=w / 2 - .08) + p.block(w, .2, .2, "putty")
        g += k.Geo.join(p.block(w * .3, .05, .06, "sepia", x=-w * .3, z=.6 + i * .7).ry(4 * i) for i in range(4))
    else:
        g += p.block(w, .2, h - .5, "putty") + p.q(w * .94, h - .72, body, -.03, h / 2 - .22, y)
        g += p.q(.2, h - .72, "putty_dark", w * .455, h / 2 - .22, y, .02) + p.block(.17, .06, h * .2, "putty", x=w * .455, y=y - .03, z=h * .46)
    top = h - .95
    if content == "404":
        g += k.print_text("404", 1.35, "graphite", lift=.035).at(-.1, y, top - .75) + k.print_text("gone, with no forwarding address", .23, "sepia", lift=.035).at(-.1, y, top - 1.75) + lines(w * .5, 3, 0, top - 2.3, y, seed)
    elif content == "image":
        g += missing_image(w * .52, h * .42, -w * .16, h * .42, y) + lines(w * .24, 9, w * .28, top, y, seed) + lines(w * .5, 2, -w * .16, h * .13, y, seed + 1, "teal")
    elif content == "guestbook":
        g += k.print_text("GUESTBOOK", .42, "oxblood", lift=.035).at(-.1, y, top - .1) + lines(w * .8, 5, 0, top - .6, y, seed)
        g += k.print_text("is anyone still here", .27, "graphite", "mono", lift=.035).at(-.1, y, top - 1.95) + p.q(.14, .26, "graphite", w * .37, top - 1.95, y, .03)
    elif content == "building":
        g += k.hazard(w * .86, .34, .4, ("yellowed", "graphite"), .02).at(-.03, y, top - .05) + k.print_text("UNDER", .52, "graphite", lift=.035).at(0, y, top - .75) + k.print_text("CONSTRUCTION", .42, "graphite", lift=.035).at(-.05, y, top - 1.3)
        g += k.print_text("since 1998", .25, "sepia", lift=.035).at(0, y, top - 1.75) + k.hazard(w * .86, .34, .4, ("yellowed", "graphite"), .02).at(-.03, y, .42)
    elif content == "text":
        g += lines(w * .72, 11, -.1, top, y, seed) + lines(w * .34, 2, -w * .24, .5, y, seed + 2, "teal")
    for s in (-1, 1):  # props that hold it up
        g += k.tube([(s * w * .36, .1, h * .72), (s * w * .4, h * .42, 0)], .07, 4, "sepia", 0)
    return g


def popup(text="OK", w=1.7, h=1.05, bar="oxblood"):
    g = p.block(w, .12, h, "putty", r=.015) + p.q(w * .95, .22, bar, 0, h - .14, -.06) + p.q(.16, .16, "putty", w * .42, h - .14, -.06, .02) + cross(.12, "graphite", .03).at(w * .42, -.06, h - .14)
    return g + lines(w * .7, 2, 0, h * .56, -.06, 3) + p.block(.5, .05, .22, "putty_dark", y=-.07, z=.12) + k.print_text(text, .15, "graphite", lift=.02).at(0, -.1, .23)


def town(env):
    fronts = {"page_404": page(5.4, 4.4, "lavender", "paper", "404", "Not found", 1), "page_image": page(5.0, 4.0, "teal", "bone", "image", "My cat (6 pictures)", 2),
              "page_build": page(4.6, 3.9, "graphite", "paper", "building", "Coming soon", 3), "page_guest": page(4.8, 4.2, "oxblood", "paper", "guestbook", "Sign it", 4),
              "page_text": page(4.4, 3.6, "lavender", "bone", "text", "Links", 5), "page_frame": page(5.0, 4.4, "putty_dark", "paper", "none", "", 6, True)}
    for n, g in fronts.items():
        env.master(n, g)
    # The main street: both sides lean towards it.
    for n, x, y, rz, ry in (("page_404", -8.0, 7.4, 34, 1.5), ("page_image", -9.6, 13.0, 40, -2), ("page_build", 9.2, 8.2, -30, -2), ("page_guest", 4.6, 11.6, -13, 1), ("page_text", -8.4, 18.6, 36, 2), ("page_frame", 9.6, 15.0, -28, 3),
                            ("page_frame", -12.4, 9.0, 52, -3), ("page_text", 14.0, 11.2, -44, -2), ("page_image", 3.8, 20.2, -16, -1), ("page_guest", -9.6, 25.0, 30, 2), ("page_text", 2.6, 28.0, -14, 3), ("page_404", 12.8, 22.0, -30, -3)):
        env.put(n, (x, y, -.04), (0, ry, rz))
    r = env.rng
    for i in range(28):  # suburbs nobody linked to
        y = r.uniform(34, 62)
        x = r.uniform(-46, 48)
        if abs(x + 5.4 + (y - 30) * .16) < 5:
            continue
        env.put(r.choice(("page_frame", "page_text", "page_frame", "page_image")), (x, y, -.3), (r.uniform(-4, 4), r.uniform(-9, 9), r.uniform(-30, 30)), r.uniform(1.2, 2.3))
    env.master("popup", popup())
    for x, y, z, rz, ry in ((-5.4, 5.0, 0, 26, -8), (-5.0, 5.6, 0, 12, 6), (6.4, 5.8, 0, -22, 5), (12.4, 5.6, 0, -34, -7), (7.2, 6.5, 0, -8, -4)):
        env.put("popup", (x, y, z), (-14, ry, rz))


def landmarks(env):
    # Somebody's pointer still hangs in the sky over the town, as if they had only just let go of the mouse.
    tip = [(0, 0), (0, 3.9), (.95, 3.0), (1.6, 4.45), (2.25, 4.15), (1.6, 2.75), (2.85, 2.65)]
    arrow = k.slab([(x, -z) for x, z in tip], .5, .03, seg=1, mat="graphite") + k.slab(k.inset2([(x, -z) for x, z in reversed(tip)], .2), .54, .02, seg=1, mat="screen_white", back=False).at(0, -.02, 0)
    env.node("float_cursor", arrow.scale(.88).ry(-7), (-6.5, 24, 6.1))
    # The loading bar on the horizon has been at 97 percent for a very long time.
    bar = p.block(34, 1.2, 4.2, "putty_dark") + p.q(33, 3.4, "shade", 0, 2.1, -.6) + k.Geo.join(p.q(1.25, 2.8, "window_cold", -15.6 + i * 1.55, 2.1, -.6, .05) for i in range(20))
    bar += p.block(1.0, 1.0, 5, "putty_dark", x=-13, z=-4.6) + p.block(1.0, 1.0, 5, "putty_dark", x=13, z=-4.6) + k.print_text("97%", 2.0, "bone", lift=.06).at(14.4, -.6, 5.6)
    env.add("far_bar", bar.at(2.5, 56, 6.4))
    # You are visitor number three.
    n = p.block(2.7, .3, 1.35, "putty", r=.03) + k.sevenseg("0000003", .5).at(0, -.17, .5) + k.print_text("YOU ARE VISITOR", .22, "graphite", lift=.02).at(0, -.15, 1.12) + p.pole(.7, .06).at(-.9, .1, -.6) + p.pole(.7, .06).at(.9, .1, -.6)
    env.add("set_story", n.rot(0, -4, 8).at(-1.4, 6.6, .58))
    env.mark("light_counter", (-1.5, 5.8, 1.1))


def street(env):
    r = env.rng
    for x, y, rz in ((-3.6, 5.2, 14), (1.5, 6.2, -10), (2.9, 6.6, 6)):  # barricades
        b = k.hazard(1.9, .3, .32, ("yellowed", "graphite"), .06).at(0, 0, .82) + k.hazard(1.9, .24, .32, ("bone", "graphite"), .06).at(0, 0, .42)
        b += k.Geo.join(k.tube([(s * .8, -.3, 0), (s * .8, .02, 1.05), (s * .8, .34, 0)], .035, 4, "sepia", 0) for s in (-1, 1)) + k.sphere(.09, 8, 5, "yellowed").at(.8, 0, 1.12)
        env.add("set_story", b.rz(rz).at(x, y, 0))
    tops = []
    for i, (x, y, h, lean) in enumerate(((-6.4, 9.4, 5.4, 4), (-6.4, 17.5, 5.9, -5), (-7.4, 27, 6.6, 3), (-9, 38, 7.4, -4), (7.0, 13.2, 5.6, -4), (6.4, 25, 6.4, 5))):
        env.add("set_poles", (p.pole(h, .09, "sepia") + p.block(1.9, .1, .1, "sepia", z=h - .5) + k.Geo.join(k.cyl(.05, .16, 0, 6, "bone").at(s * .8, 0, h - .4) for s in (-1, 1))).ry(lean).at(x, y, 0))
        tops.append([(x + s * .8 + h * math.sin(math.radians(lean)), y, h - .25) for s in (-1, 1)])
    for a, b in ((0, 1), (1, 2), (2, 3), (4, 5)):
        env.add("set_poles", *[p.cable(tops[a][j], tops[b][j], .025, .9 + .5 * j, seg=3, n=8) for j in (0, 1)])
    env.node("sway_link", k.tube([(0, 0, 0), (.05, 0, -.8), (-.05, 0, -1.7)], .025, 4, "rubber", 3) + p.sign("home", .9, .3, "bone", "teal").at(-.05, 0, -1.85), (-5.6, 9.3, 4.9))
    # Hyperlinks are the road markings.
    for text, x, y, s, rz in (("next page >", -1.9, 3.7, .74, 4), ("back to top ^", 5.0, -1.9, .5, -3), ("click here", -5.2, -1.2, .56, 2), ("webring", 8.8, 3.6, .6, -8)):
        g = k.print_text(text, s, "teal", lift=.012).face("top") + k.quad(len(text) * s * .47, s * .07, "teal", 0, -s * .5, .012).face("top")
        env.add("set_road", g.rz(rz).at(x, y, 0))
    env.master("sheet", e.raw([(-.2, -.28, .02), (.2, -.28, .06), (.2, .28, .02), (-.2, .28, .09)] * 2, [(0, 1, 2, 3), (7, 6, 5, 4)], "paper"))
    for _ in range(54):
        x, y = r.uniform(-11, 14), r.uniform(-3, 13)
        env.put("sheet", (x, y, 0), (r.uniform(-8, 8), r.uniform(-8, 8), r.uniform(0, 360)), r.uniform(.6, 1.3))
    # Tumbleweed: patch cable.
    for i, (x, y, s) in enumerate(((3.6, 4.7, .5), (-10.4, 5.4, .6), (10.5, 4.6, .42))):
        ball = k.Geo.join(k.torus(s * r.uniform(.8, 1), .028, 14, 4, ("graphite", "teal", "sepia", "graphite", "ribbon")[j % 5]).rot(r.uniform(0, 180), r.uniform(0, 180), 0) for j in range(9))
        env.node(f"float_weed_{i}", ball, (x, y, s * .92))


def wreckage(env):
    """Page furniture that has come loose and hangs in the air."""
    r = env.rng
    bits = [p.block(1.6, .12, .4, "putty", r=.01) + p.q(1.5, .28, "lavender", 0, .2, -.06), p.block(.5, .1, .5, "putty", r=.01) + cross(.3, "graphite", .02).at(0, -.05, .25),
            p.block(.24, .12, 2.2, "putty_dark") + p.block(.2, .08, .5, "putty", y=-.06, z=1.2), p.block(1.3, .06, 1.0, "bone") + missing_image(1.1, .8, 0, .5, -.03), popup("Yes", 1.5, .9, "lavender")]
    for i, (x, y, z) in enumerate(((-7.4, 12.5, 4.9), (.6, 18, 6.0), (1.9, 13.5, 4.7), (6.8, 17.5, 5.8), (-7.6, 21, 6.4), (11.6, 14, 5.0), (-2.4, 30, 8.2), (5.0, 33, 9.0), (-11.6, 15.6, 5.4))):
        env.node(f"float_bit_{i}", bits[i % len(bits)], (x, y, z), (r.uniform(-25, 25), r.uniform(-35, 35), r.uniform(-30, 30)), r.uniform(.8, 1.5))


def foreground(env):
    env.node("near_L_low", popup("Yes", .95, .7, "lavender").rot(-6, 12, 24).at(-.12, 0, -1.3), (0, 0, 0))
    left = popup("OK", .9, .62, "teal").rot(4, -9, 30).at(-.24, .1, -.42)
    env.node("near_L", left, (0, 0, 0))
    right = p.block(.3, .2, 2.9, "putty_dark", x=.16, z=-1.6) + p.block(.25, .12, .7, "putty", x=.16, y=-.1, z=-.55) + k.poly([(-.08, -.05), (.08, -.05), (0, .08)], "graphite", .02).at(.16, -.1, .8)
    env.node("near_R", right, (0, 0, 0))
    env.node("near_R_low", popup("OK", .8, .56, "oxblood").rot(-8, -10, -26).at(.08, 0, -1.28), (0, 0, 0))
    top = p.cable((-3.6, 0, .3), (.4, 0, .16), .012, .22, seg=5, n=12) + p.cable((.4, 0, .16), (3.6, 0, .36), .012, .26, seg=5, n=12) + p.cable((-3.6, .1, .2), (3.6, .1, .24), .009, .34, seg=5, n=14)
    env.node("near_T", top, (0, 0, 0))


def build():
    env = e.Env("deadinternet", 23)
    env.add("floor", e.sheet(-66, 70, -22, 92, 56, 46, lambda x, y: 0.0, "soil"))
    town(env)
    landmarks(env)
    street(env)
    wreckage(env)
    foreground(env)
    return env


if __name__ == "__main__":
    e.main(build)
