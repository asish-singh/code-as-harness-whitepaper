"""Summarize runs.json into per-task and overall accuracy tables."""
import json, os, collections

BASE = os.path.join(os.path.dirname(__file__), "..", "results")
runs = json.load(open(os.path.join(BASE, "runs.json")))

acc = collections.defaultdict(lambda: {"control": [0, 0], "test": [0, 0]})
secs = collections.defaultdict(list)
for r in runs:
    a = acc[r["task"]][r["condition"]]
    a[1] += 1
    a[0] += bool(r["correct"])
    secs[r["condition"]].append(r["seconds"])

print(f"{'task':20s} {'control':>10s} {'test':>10s}")
tot = {"control": [0, 0], "test": [0, 0]}
for task in sorted(acc):
    row = acc[task]
    for c in tot:
        tot[c][0] += row[c][0]
        tot[c][1] += row[c][1]
    print(f"{task:20s} {row['control'][0]}/{row['control'][1]:>8} "
          f"{row['test'][0]}/{row['test'][1]:>9}")
print("-" * 42)
for c in ("control", "test"):
    k, n = tot[c]
    print(f"{c}: {k}/{n} = {100*k/n:.0f}%  "
          f"(mean {sum(secs[c])/len(secs[c]):.0f}s per session)")
