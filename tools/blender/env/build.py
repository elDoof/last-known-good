"""Build several region sets in one Blender session, so they take one place in the queue.

tools/blender/bl.sh tools/blender/env/build.py -- motherboard cooling     (no names: all of them)
"""
import importlib
import json
import sys
import traceback
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import envkit as e  # noqa: E402

REGIONS = ("motherboard", "junkyard", "cooling", "blackmarket", "deadinternet", "mainframe", "secret")


def main():
    names = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    failed = []
    for name in names or REGIONS:
        try:
            info = e.export(importlib.import_module(name).build())
            print("REGION", json.dumps(info), flush=True)
            if info["over_budget"]:
                failed.append(name)
        except Exception:  # report every broken region, keep building the others
            traceback.print_exc()
            failed.append(name)
    if failed:
        print("FAILED REGIONS", failed, flush=True)
        sys.exit(1)


main()
