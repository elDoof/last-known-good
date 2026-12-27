"""Build models: geometry -> GLB -> studio preview.

Blender -b -P tools/blender/build.py -- popup redline --preview
Options: --all          every file in models/
         --preview      render docs/shots/models/<id>.png
         --no-export    skip the GLB
         --res N        preview size (default 1024)      --samples N   (default 96)
         --az D --el D  camera angle                     --light NAME  see studio.LIGHTS
         --fit F        1.14 is the default framing, 0.5 is a close-up; aim with --at X Y Z (metres)
         --views        also render <id>_back.png and <id>_side.png at half size
         --draft        do not export, only warn when over the triangle budget
         --out DIR      write previews somewhere else (drafts)
"""
import argparse
import importlib
import json
import sys
import time
import traceback
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import kit as k  # noqa: E402

SHOTS = HERE.parents[1] / "docs/shots/models"


def parse():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    p = argparse.ArgumentParser(prog="build.py")
    p.add_argument("ids", nargs="*")
    p.add_argument("--all", action="store_true")
    p.add_argument("--preview", action="store_true")
    p.add_argument("--no-export", action="store_true")
    p.add_argument("--draft", action="store_true")
    p.add_argument("--views", action="store_true")
    p.add_argument("--res", type=int, default=1024)
    p.add_argument("--samples", type=int, default=96)
    p.add_argument("--az", type=float)
    p.add_argument("--el", type=float)
    p.add_argument("--light")
    p.add_argument("--fit", type=float)
    p.add_argument("--at", type=float, nargs=3)
    p.add_argument("--out", type=Path, default=SHOTS)
    a = p.parse_args(argv)
    if a.all:
        a.ids = sorted(f.stem for f in (HERE / "models").glob("*.py") if not f.stem.startswith("_"))
    if not a.ids:
        p.error("name at least one model id, or use --all")
    return a


def make(id, a):
    """Build one model and return a one-line summary dict."""
    t0 = time.time()
    k.reset()
    mod = importlib.import_module(f"models.{id}")
    m = mod.build()
    if m.id != id:
        raise ValueError(f"build() returned id '{m.id}', file is '{id}'")
    warns = m.check(a.draft)
    m.realise()
    info = dict(id=id, kind=m.kind, tris=m.tris, surfaces=m.surfaces, parts=len(m.parts),
                height=round(float(m.bounds()[1][2] - m.bounds()[0][2]), 2))
    if not (a.no_export or a.draft):
        path = m.export()
        info["glb_kb"] = path.stat().st_size // 1024
    info["build_s"] = round(time.time() - t0, 1)
    if a.preview or a.views:
        opts = {"samples": a.samples, "res": (a.res, a.res), **getattr(mod, "SHOT", {})}
        opts.update({n: v for n, v in (("az", a.az), ("el", a.el), ("light", a.light), ("fit", a.fit), ("target", a.at)) if v is not None})
        t1 = time.time()
        k.portrait(m, a.out / f"{id}.png", **opts)
        info["render_s"] = round(time.time() - t1, 1)
    if a.views:
        _views(m, a, opts)
    info["warnings"] = warns
    return info


def _views(m, a, opts):
    """Turnaround drafts. The studio is rebuilt around the same objects."""
    for name, az in (("back", 205.0), ("side", 95.0)):
        k.studio.strike()
        k.shoot(a.out / f"{m.id}_{name}.png", **{**opts, "az": az, "res": (a.res // 2,) * 2, "samples": 32})


def main():
    a, failed = parse(), []
    for id in a.ids:
        try:
            print("BUILT", json.dumps(make(id, a)), flush=True)
        except Exception as e:  # report every broken model, keep building the others
            failed.append(id)
            traceback.print_exc()
            print("FAILED", id, e, flush=True)
    if failed:
        print("FAILED MODELS", failed)
        sys.exit(1)


main()
