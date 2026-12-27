"""Summarises bot runs: win rates, act reach, deadliest and mildest fights, overflow wins."""
import collections
import json
import sys

runs = [json.loads(line) for path in sys.argv[1:] for line in open(path)]
by_char = collections.defaultdict(list)
for r in runs:
    by_char[r["char"]].append(r)
print(f"{'character':12} runs  win%  act2%  act3%  floor  deck  overflow")
for char, rs in by_char.items():
    n = len(rs)
    pct = lambda f: 100 * sum(1 for r in rs if f(r)) / n
    overflow = sum(f["overflow"] for r in rs for f in r["fights"])
    print(f"{char:12} {n:4} {pct(lambda r: r['won']):5.0f} {pct(lambda r: r['act'] >= 2):6.0f} {pct(lambda r: r['act'] >= 3):6.0f}"
          f" {sum(r['floor'] for r in rs) / n:6.1f} {sum(r['deck'] for r in rs) / n:5.1f} {overflow:6}")

fights = collections.defaultdict(list)
for r in runs:
    for f in r["fights"]:
        fights[(f["act"], f["region"], f["tier"], "+".join(sorted(f["foes"])))].append(f)


def line(key, fs):
    n = len(fs)
    return (f"  act{key[0]} {key[1]:12} {key[2]:7} n={n:3} lose={100 * sum(not f['won'] for f in fs) / n:3.0f}%"
            f" hp-{sum(f['lost'] for f in fs) / n:4.1f} turns={sum(f['turns'] for f in fs) / n:4.1f}  {key[3]}")


for tier in ("combat", "elite", "boss"):
    rows = [(k, v) for k, v in fights.items() if k[2] == tier and len(v) >= 3]
    rows.sort(key=lambda kv: -sum(f["lost"] for f in kv[1]) / len(kv[1]))
    print(f"\n{tier}: hardest, then easiest")
    for k, v in rows[:9] + (rows[-5:] if len(rows) > 14 else rows[9:]):
        print(line(k, v))
print("\nkillers:", collections.Counter(r["killer"] for r in runs if r["killer"]).most_common(14))
print("endings:", collections.Counter(r["ending"] for r in runs if r["won"]).most_common())
print("turn averages by act/tier:")
for key in sorted({(k[0], k[2]) for k in fights}):
    fs = [f for k, v in fights.items() if (k[0], k[2]) == key for f in v]
    print(f"  act{key[0]} {key[1]:7} turns {sum(f['turns'] for f in fs) / len(fs):4.1f}  hp lost {sum(f['lost'] for f in fs) / len(fs):5.1f}")
