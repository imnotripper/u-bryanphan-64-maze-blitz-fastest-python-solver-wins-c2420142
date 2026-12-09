#!/usr/bin/env python3
"""Render docs/benchmark.png from docs/benchmark-results.json.

Bar chart: public-example runtimes + synthetic stress batches vs the
0.75 s cap. Run after benchmark.py.
"""

import json
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(HERE, "docs", "benchmark-results.json")) as f:
    res = json.load(f)

labels = []
times = []
colors = []
for case, r in res["examples"].items():
    labels.append(case)
    times.append(r["seconds"])
    colors.append("#2f7d32" if r["pass"] else "#c62828")
for name, r in res["synthetic"].items():
    labels.append(name.replace("stress-", ""))
    times.append(r["seconds"])
    colors.append("#2f7d32" if r["pass"] else "#c62828")

fig, ax = plt.subplots(figsize=(9.0, 4.4), dpi=110)
bars = ax.bar(labels, times, color=colors, width=0.6)
ax.axhline(0.75, color="#c62828", linestyle="--", linewidth=1.2,
           label="cap 0.75 s per test")
for b, t in zip(bars, times):
    ax.text(b.get_x() + b.get_width() / 2, t + 0.02, f"{t:.3f} s",
            ha="center", va="bottom", fontsize=9)
ax.set_ylabel("seconds (wall, incl. Python start)")
ax.set_title("64-Maze Blitz — local benchmark (this VM, CPython 3.12)")
ax.set_ylim(0, max(times + [0.75]) * 1.3)
ax.legend(loc="upper right", fontsize=9)
ax.grid(axis="y", alpha=0.3)
fig.tight_layout()
out = os.path.join(HERE, "docs", "benchmark.png")
fig.savefig(out)
print("wrote", out, os.path.getsize(out), "bytes")
