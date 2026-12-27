"""Registry for card illustrations. Each scene is a function that returns what stands on the table."""
import importlib
import math
import sys
from dataclasses import dataclass, field
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE.parent))
import kit as k  # noqa: E402

BACKS = ("flat", "burst", "rings", "grid", "split", "stripes", "sun")
SCENES = {}


@dataclass(frozen=True)
class Scene:
    build: object
    back: str = "flat"
    shot: dict = field(default_factory=dict)


def card(card_id, back="flat", **shot):
    """Register a scene. back is the printed backdrop; shot takes any argument of k.card_shot() except paper.

    The function returns a Geo, a creature(), or a list of them. All geometry shares one set of axes:
    Z up, front is -Y, floor at z=0.
    """
    if back not in BACKS:
        raise ValueError(f"{card_id}: unknown back {back!r}, choose from {BACKS}")
    if card_id in SCENES:
        raise ValueError(f"{card_id} is illustrated twice")

    def register(build):
        SCENES[card_id] = Scene(build, back, shot)
        return build
    return register


def creature(name, x=0.0, y=0.0, turn=0.0, scale=1.0):
    """A finished enemy or character model, dressed and placed. Return it from a scene like any Geo."""
    sys.path.insert(0, str(HERE.parent / "models"))
    model = importlib.import_module(name).build()
    model.realise()
    model.dress()
    for ob in model.objects.values():
        if ob.parent is None:
            ob.location = (ob.location.x * scale + x, ob.location.y * scale + y, ob.location.z * scale)
            ob.scale = (scale,) * 3
            ob.rotation_euler.z += math.radians(turn)
    return model
