"""Rewrites the function reference in KIT.md from the code, so it cannot go stale.

Blender -b -P tools/blender/kitdoc.py
"""
import importlib
import inspect
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
START, END = "<!-- reference:start -->", "<!-- reference:end -->"
MODULES = (("prims", "Outlines and solids"), ("geo", "Repeat, pose, bevel"), ("parts_fit", "Fittings, prints, connectors, cables"),
           ("parts_board", "Board components"), ("parts_case", "Cases, monitors, fans, media, keys"), ("parts_body", "Creature parts"),
           ("studio", "Studio"))
SKIP = {"to_bmesh", "from_bmesh", "scene_points"}


def signature(fn):
    text = str(inspect.signature(fn))
    text = re.sub(r": (?:Geo|int|float|str|Model|'[^']*')(?=[,)= ])", "", text)
    return re.sub(r" -> .*$", "", text).replace("'", '"')


def reference():
    out = []
    for mod_name, title in MODULES:
        mod = importlib.import_module(f"kitlib.{mod_name}")
        out.append(f"\n### {title} (`{mod_name}`)\n")
        for name, fn in vars(mod).items():
            if name.startswith("_") or name in SKIP or getattr(fn, "__module__", "") != mod.__name__:
                continue
            if not inspect.isfunction(fn):
                continue
            doc = " ".join((inspect.getdoc(fn) or "").split("\n\n")[0].split())
            out.append(f"- `{name}{signature(fn)}` {doc}")
    geo = importlib.import_module("kitlib.geo")
    out.append("\n### Geo methods (all return a new Geo)\n")
    for name, fn in vars(geo.Geo).items():
        fn = fn.__func__ if isinstance(fn, staticmethod) else fn
        if name.startswith("_") or not inspect.isfunction(fn):
            continue
        doc = " ".join((inspect.getdoc(fn) or "").split("\n\n")[0].split())
        out.append(f"- `.{name}{signature(fn).replace('(self, ', '(').replace('(self)', '()')}` {doc}".rstrip())
    return "\n".join(out) + "\n"


def main():
    path = HERE / "KIT.md"
    text = path.read_text()
    if START not in text or END not in text:
        raise SystemExit("KIT.md has lost its reference markers")
    head, rest = text.split(START, 1)
    tail = rest.split(END, 1)[1]
    path.write_text(f"{head}{START}\n{reference()}{END}{tail}")
    print("KIT.md reference updated")


main()
