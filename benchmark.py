#!/usr/bin/env python3
"""Benchmark + correctness harness for the 64-Maze Blitz solver.

1. Runs main.py over the kit's 3 public examples and diffs vs reference.
2. Generates stress batches (64x120x120 random, serpentine perfect maze,
   open grids, E-boxed-in pockets, single 120x120 braided maze) and times
   each against the 0.75 s cap.
3. Cross-checks every answer against an independent naive deque BFS.

Usage: python3 benchmark.py [--kit <kit dir>] [--out <results json>]
Prints a table; exits 1 if any example or cross-check fails.
"""

import argparse
import json
import os
import random
import subprocess
import sys
import time
from collections import deque

HERE = os.path.dirname(os.path.abspath(__file__))


def run_solver(inp_path, tag):
    """Run main.py the way the grader does: one case mounted at /input."""
    import shutil
    in_dir = os.path.join(HERE, ".bench-tmp", f"in-{tag}")
    out_dir = os.path.join(HERE, ".bench-tmp", f"out-{tag}")
    shutil.rmtree(in_dir, ignore_errors=True)
    shutil.rmtree(out_dir, ignore_errors=True)
    os.makedirs(in_dir)
    os.makedirs(out_dir)
    name = os.path.basename(inp_path)
    shutil.copy(inp_path, os.path.join(in_dir, name))
    env = dict(os.environ)
    env["MAKEFUN_INPUT_DIR"] = in_dir
    env["MAKEFUN_OUTPUT_DIR"] = out_dir
    t0 = time.perf_counter()
    r = subprocess.run(
        [sys.executable, os.path.join(HERE, "main.py")],
        env=env, capture_output=True, text=True, timeout=120,
    )
    dt = time.perf_counter() - t0
    if r.returncode != 0:
        raise RuntimeError(f"solver failed: {r.stderr[-2000:]}")
    out_name = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
    with open(os.path.join(out_dir, out_name)) as f:
        return f.read(), dt


def naive_answers(text):
    """Independent reference: deque BFS over (row, col) pairs, per maze."""
    toks = text.split()
    t = int(toks[0])
    idx = 1
    out = []
    for _ in range(t):
        r = int(toks[idx])
        c = int(toks[idx + 1])
        idx += 2
        grid = toks[idx:idx + r]
        idx += r
        s = e = None
        for i, row in enumerate(grid):
            if "S" in row:
                s = (i, row.index("S"))
            if "E" in row:
                e = (i, row.index("E"))
        dq = deque([(s[0], s[1], 0)])
        seen = {s}
        ans = -1
        while dq:
            i, j, d = dq.popleft()
            if (i, j) == e:
                ans = d
                break
            for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                ni, nj = i + di, j + dj
                if 0 <= ni < r and 0 <= nj < c and (ni, nj) not in seen \
                        and grid[ni][nj] != "#":
                    seen.add((ni, nj))
                    dq.append((ni, nj, d + 1))
        out.append(str(ans))
    return out


def fmt_mazes(mazes):
    lines = [str(len(mazes))]
    for grid in mazes:
        lines.append(f"{len(grid)} {len(grid[0])}")
        lines.extend(grid)
    return "\n".join(lines) + "\n"


def gen_random_maze(rng, r, c, p):
    grid = []
    for _ in range(r):
        grid.append("".join("#" if rng.random() < p else "."
                            for _ in range(c)))
    cells = [(i, j) for i in range(r) for j in range(c)
             if grid[i][j] == "."]
    s = rng.choice(cells)
    e = rng.choice(cells)
    while e == s:
        e = rng.choice(cells)
    grid = [list(row) for row in grid]
    grid[s[0]][s[1]] = "S"
    grid[e[0]][e[1]] = "E"
    return ["".join(row) for row in grid]


def gen_perfect_maze(rng, r, c):
    """Randomized-DFS perfect maze (1-cell corridors), r/c odd preferred."""
    if r % 2 == 0:
        r -= 1
    if c % 2 == 0:
        c -= 1
    grid = [["#"] * c for _ in range(r)]
    stack = [(0, 0)]
    grid[0][0] = "."
    seen = {(0, 0)}
    while stack:
        i, j = stack[-1]
        opts = []
        for di, dj in ((0, 2), (0, -2), (2, 0), (-2, 0)):
            ni, nj = i + di, j + dj
            if 0 <= ni < r and 0 <= nj < c and (ni, nj) not in seen:
                opts.append((ni, nj, i + di // 2, j + dj // 2))
        if not opts:
            stack.pop()
            continue
        ni, nj, wi, wj = rng.choice(opts)
        seen.add((ni, nj))
        grid[wi][wj] = "."
        grid[ni][nj] = "."
        stack.append((ni, nj))
    grid[0][0] = "S"
    grid[r - 1][c - 1] = "E"
    return ["".join(row) for row in grid]


def gen_pocket_maze(rng, r, c):
    """E shut inside a small walled pocket; the rest open."""
    grid = [["."] * c for _ in range(r)]
    pr, pc = rng.randrange(2, r - 4), rng.randrange(2, c - 4)
    for i in range(pr - 1, pr + 2):
        for j in range(pc - 1, pc + 2):
            grid[i][j] = "#"
    grid[pr][pc] = "E"
    grid[0][0] = "S"
    return ["".join(row) for row in grid]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--kit", default=os.path.expanduser(
        "~/workspace/makefun/kits/64-maze/"
        "u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142-kit"))
    ap.add_argument("--out", default=os.path.join(HERE, "docs",
                                                  "benchmark-results.json"))
    args = ap.parse_args()

    tmp = os.path.join(HERE, ".bench-tmp")
    os.makedirs(tmp, exist_ok=True)
    results = {"examples": {}, "synthetic": {}}
    ok = True

    # 1. public examples --------------------------------------------------
    print(f"{'example':<16}{'time':>9}  result")
    for case in ["ex1-brief", "ex2-edges", "p1-practice"]:
        inp = os.path.join(args.kit, "examples", "input", case + ".in")
        ref = os.path.join(args.kit, "examples", "reference", case + ".out")
        got, dt = run_solver(inp, case)
        with open(ref) as f:
            want = f.read()
        passed = got == want
        ok &= passed
        results["examples"][case] = {"seconds": round(dt, 4), "pass": passed}
        print(f"{case:<16}{dt:>8.3f}s  {'PASS' if passed else 'FAIL'}")

    # determinism: the practice test run twice must be byte-identical
    inp = os.path.join(args.kit, "examples", "input", "p1-practice.in")
    got1, _ = run_solver(inp, "determ1")
    got2, _ = run_solver(inp, "determ2")
    det = got1 == got2
    ok &= det
    results["determinism"] = {"practice_twice_identical": det}
    print(f"{'determinism':<16}{'':>9}  {'PASS' if det else 'FAIL'} "
          f"(practice run twice, byte-identical)")

    # 2. synthetic stress batches ------------------------------------------
    rng = random.Random(42)
    batches = {
        "stress-64x120": [gen_random_maze(rng, 120, 120, 0.30)
                          for _ in range(64)],
        "stress-open": [gen_random_maze(rng, 120, 120, 0.05)
                        for _ in range(19)],
        "stress-serpentine": [gen_perfect_maze(rng, 119, 119)
                              for _ in range(8)],
        "stress-pocket": [gen_pocket_maze(rng, 120, 120)
                          for _ in range(26)],
        "stress-single": [gen_perfect_maze(rng, 119, 119)],
    }
    for name, mazes in batches.items():
        text = fmt_mazes(mazes)
        cells = sum(len(g) * len(g[0]) for g in mazes)
        inp = os.path.join(tmp, name + ".in")
        with open(inp, "w") as f:
            f.write(text)
        got, dt = run_solver(inp, name)
        want = naive_answers(text)
        passed = got.split() == want
        ok &= passed
        results["synthetic"][name] = {
            "mazes": len(mazes), "cells": cells,
            "seconds": round(dt, 4), "cap_seconds": 0.75,
            "pass": passed, "cap_met": dt <= 0.75,
        }
        print(f"{name:<16}{dt:>8.3f}s  {'PASS' if passed else 'FAIL'} "
              f"({len(mazes)} mazes, {cells} cells, cap 0.75s: "
              f"{'MET' if dt <= 0.75 else 'MISSED'})")

    with open(args.out, "w") as f:
        json.dump(results, f, indent=2)
    print("results ->", args.out)
    print("ALL PASS" if ok else "FAILURES PRESENT")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
