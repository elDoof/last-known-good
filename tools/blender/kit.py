"""LAST KNOWN GOOD modelling kit. `import kit as k` gives everything; see KIT.md.

The code lives in kitlib/:
  geo         Geo container, transforms, row/grid/ring, bevel
  prims       2D outlines, box, slab, cyl, lathe, sweep, tube, loft, hull, text, cut, blob
  parts_fit   labels, screws, lamps, lenses, vents, connectors, cables
  parts_board chips, capacitors, coils, heatsinks, boards
  parts_case  monitors, towers, fans, disks, reels, platters, keys
  parts_body  limbs, claws, teeth, wheels, treads
  materials   the art-bible materials
  model       Model / Part, checks, bake, glTF export
  studio      lighting and renders
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

from kitlib.geo import *            # noqa: F401,F403,E402
from kitlib.prims import *          # noqa: F401,F403,E402
from kitlib.parts_fit import *      # noqa: F401,F403,E402
from kitlib.parts_board import *    # noqa: F401,F403,E402
from kitlib.parts_case import *     # noqa: F401,F403,E402
from kitlib.parts_body import *     # noqa: F401,F403,E402
from kitlib import faces, materials, studio  # noqa: F401,E402
from kitlib.model import KINDS, Model, Part  # noqa: F401,E402
from kitlib.studio import PAPERS, card_shot, place, portrait, reset, shoot  # noqa: F401,E402
