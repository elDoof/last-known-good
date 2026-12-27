"""SESSION 0: the mainframe before anyone painted it. Bare forms, no labels, no wear, one cursor waiting for input.

A desk, a lamp and a blue chair stand in it. The chair is the only colour and the lamp the only warm light, on purpose.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import envkit as e  # noqa: E402
import envparts as p  # noqa: E402
import kit as k  # noqa: E402
import mainframe as m  # noqa: E402

CURSOR = 24.0  # metres down the nave
DESK = (-.75, 6.6)
CHAIR = (-2.35, 5.1)
ROOM = 1.3  # the furniture is a little larger than life, so it reads from the far side of a fight


def plain_unit():
    """A tape unit from before it had a face."""
    return p.block(2.7, 2.6, .35, "putty", r=.03) + p.block(2.0, 2.0, 4.4, "putty", z=.35, r=.05) + p.block(2.4, 2.3, .25, "putty", z=4.75, r=.02) + p.block(1.6, .5, 2.6, "putty", y=.1, z=5.0)


def scaffold(w=3.0, h=5.6):
    g = k.Geo.join(p.block(.07, .07, h, "putty_dark", x=x * w / 2, y=y) for x in (-1, 1) for y in (0, 1.2))
    for z in (1.8, 3.6, 5.4):
        g += p.block(w + .3, 1.3, .07, "putty_dark", y=.6, z=z) + p.block(w, .05, .05, "putty_dark", z=z + .7)
    return g + k.tube([(-w / 2, 0, 0), (w / 2, 0, 3.6)], .03, 4, "putty_dark", 0)


def hall(env):
    env.master("unit", plain_unit())
    env.master("rib", m.arch(mat="putty"))
    env.master("scaffold", scaffold())
    for i in range(m.BAYS + 2):
        for s in (-1, 1):
            if (i, s) in ((1, 1), (3, -1)):  # not built yet
                env.put("scaffold", (*m.at(i * m.BAY, s * m.HALF), 0), (0, 0, m.TURN - s * 16))
                continue
            env.put("unit", (*m.at(i * m.BAY, s * m.HALF + (1.0 if s > 0 else 0)), 0), (0, 0, m.TURN - s * 14))
        if i not in (1, 4):
            env.put("rib", (*m.at(i * m.BAY, .5), 0), (0, 0, m.TURN), (1.06, 1, 1))
    # The cursor. It blinks once a second and has never been answered.
    env.add("set_plinth", m.down(p.block(6, 4, .4, "putty", r=.04), CURSOR), m.down(p.block(4.6, 3, .4, "putty", r=.04), CURSOR, 0, .4))
    env.node("cursor_block", p.block(2.6, .8, 5.6, "screen_white"), (*m.at(CURSOR), .8), (0, 0, m.TURN))
    env.mark("light_cursor", (*m.at(CURSOR - 3.0), 3.2))


def desk_lamp():
    """Jointed lamp on a round foot, bent over the crossword and tipped so that its bulb can be seen."""
    g = k.cyl(.14, .04, .008, 12, "graphite") + k.tube([(0, 0, .04), (.12, .02, .4), (-.22, -.04, .72)], .016, 5, "graphite", 0) + k.sphere(.03, 6, 4, "graphite").at(.12, .02, .4)
    shade = k.lathe([(.2, -.22), (.08, -.03), (.03, .02)], 14, "graphite", sharp=70) + k.lathe([(.07, -.04), (.19, -.21)], 14, "lamp_warm", sharp=70)
    return g + (shade + k.sphere(.09, 10, 6, "lamp_warm").at(0, 0, -.15)).rot(-42, 20, 0).at(-.25, -.05, .72)


def desk():
    top = .92
    g = p.block(2.3, .95, .08, "putty", z=top - .08, r=.01) + p.block(.5, .8, .7, "putty", x=.8, z=.12) + k.Geo.join(p.block(.07, .07, top - .08, "putty", x=-1.05, y=y) for y in (-.38, .38))
    g += k.Geo.join(p.q(.44, .02, "shade", .8, .3 + i * .22, -.4) + p.q(.12, .03, "putty_dark", .8, .39 + i * .22, -.4, .02) for i in range(3)) + p.block(.5, .8, .12, "putty", x=.8)
    g += p.crt(.86, .74, "shade", "putty").at(.05, .12, top) + p.keyboard(.92, .32, "putty").at(.05, -.3, top) + desk_lamp().at(.92, .1, top)
    # Tea on the left, away from the keys, and the crossword with a pencil in it.
    g += k.lathe([(.05, 0), (.075, .13), (.062, .13), (.04, .02)], 12, "bone").at(-.86, -.1, top) + k.torus(.035, .01, 8, 4, "bone").rx(90).at(-.95, -.1, top + .07) + k.disc(.06, "sepia", 12, 0).face("top").at(-.86, -.1, top + .11)
    paper = k.quad(.36, .42, "paper", 0, 0, .004).face("top") + k.Geo.join(k.quad(.04, .04, "graphite", 0, 0, .008).face("top").at(-.1 + (i * 3 % 5) * .05, -.1 + (i * 7 % 6) * .05, 0) for i in range(9))
    return g + (paper + k.cyl(.009, .24, 0, 5, "sepia").stand("left").rz(28).at(.04, .02, .014)).rz(-14).at(.62, -.28, top)


def chair():
    """An office chair, blue, worn pale at the edges. It faces -Y: it has been turned round to look at the door."""
    g = k.box(.72, .7, .14, .05, 2, "office_blue").at(0, 0, .6) + k.box(.66, .12, .78, .05, 2, "office_blue").rx(-9).at(0, .38, 1.16)
    g += p.block(.09, .05, .5, "graphite", y=.42, z=.55) + k.cyl(.045, .4, .005, 8, "graphite").at(0, 0, .14)
    g += k.ring(p.block(.36, .06, .05, "graphite", x=.18, z=.08) + k.cyl(.045, .05, .01, 8, "graphite").stand("front").at(.34, .02, .045), 5, "z", 18)
    # Somebody's cardigan over the back.
    g += k.box(.7, .2, .16, .05, 1, "bone").rx(-9).at(0, .43, 1.53) + p.block(.6, .05, .5, "bone", y=.53, z=1.02)
    return g + k.Geo.join(k.tube([(s * .33, .4, 1.55), (s * .4, .36, 1.25), (s * .37, .34, .96)], .045, 6, "bone", 3) for s in (-1, 1))


def room(env):
    env.add("set_desk", desk().scale(ROOM).rz(9).at(*DESK, 0))
    env.add("set_chair", chair().scale(ROOM).rz(-24).at(*CHAIR, 0))
    env.mark("light_lamp", (DESK[0] + .75, DESK[1] - .5, 1.75))


def build():
    env = e.Env("secret", 40)
    env.add("floor", e.sheet(-48, 40, -22, 76, 44, 46, lambda x, y: 0.0, "soil"))
    hall(env)
    room(env)
    # Only the top edge is framed: tape that nothing has been written on yet.
    env.node("near_T", k.Geo.join(p.ribbon_sheet(.1 + .03 * (i % 3), .2 + .07 * ((i * 5) % 4), "paper", .05, 6, i).at(-2.9 + i * .83, .05 * i % .2, .2) for i in range(8)), (0, 0, 0))
    return env


if __name__ == "__main__":
    e.main(build)
