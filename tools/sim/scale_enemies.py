"""Scales enemy HP and damage by region and tier, always from the committed values, so runs do not compound.
Usage: python3 -I tools/sim/scale_enemies.py base_ref 'motherboard,junkyard/boss=0.88,0.9' ...   (hp factor, damage factor)"""
import json
import subprocess
import sys

ref, rules = sys.argv[1], [r.split("=") for r in sys.argv[2:]]


def scale_ops(node, k):
    if isinstance(node, list):
        for item in node:
            scale_ops(item, k)
    elif isinstance(node, dict):
        if node.get("op") == "damage" and isinstance(node.get("n"), (int, float)) and node["n"] > 1:
            node["n"] = max(1, round(node["n"] * k))
        for value in node.values():
            scale_ops(value, k)


for region in ("motherboard", "junkyard", "cooling", "blackmarket", "deadinternet", "mainframe", "secret"):
    path = f"data/enemies/{region}.json"
    text = subprocess.check_output(["git", "show", f"{ref}:{path}"], text=True)
    data = json.loads(text)
    for enemy in data["items"]:
        for where, factors in rules:
            regions, tier = where.split("/")
            if region in regions.split(",") and enemy["tier"] == tier:
                hp, dmg = map(float, factors.split(","))
                enemy["hp"] = [round(v * hp) for v in enemy["hp"]]
                scale_ops([enemy["moves"], enemy.get("phases", [])], dmg)
    with open(path, "w") as out:
        out.write(json.dumps(data, indent=1, ensure_ascii=False) + "\n")
