# 64-maze-blitz

[![make.fun · u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![rank](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/imnotripper/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/rank.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![reward](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/imnotripper/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/reward.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)

Bit-parallel BFS solver for the [64-Maze Blitz](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142) bounty on make.fun — fastest Python solver wins.

## How it works

- **Bit-parallel BFS**: each maze row is one Python big-int bitboard. One BFS layer expands a whole 120-wide row per integer op — shifts for left/right, the neighbouring rows' frontiers for up/down.
- **Active rows only**: each layer touches the rows holding frontier bits plus their neighbours, never the whole grid. A serpentine corridor keeps ~2–3 active rows per layer instead of 120.
- **Corridor fast path**: when the frontier collapses to a single cell, the solver walks the corridor directly (one neighbour at a time) instead of paying a full bitboard layer per step — the spiral/serpentine hidden tests have answers up to ~4,000 steps.
- **File I/O only**: reads `/input/<id>.in`, writes `/output/<id>.out` (stdin is closed and stdout ignored in grading). One line per maze: fewest steps, or -1.

A bidirectional BFS was considered and not used: with active rows + the corridor walk, the single-direction search is already at the reference's pace (practice test 0.128 s vs the 0.75 s cap), and the walk covers the long-corridor cases where bidirectional helps least.

## Run it

```sh
python3 main.py
```

The grader mounts one case at `/input/<id>.in` and reads `/output/<id>.out`. For a local run, point the two env vars at your own dirs:

```sh
MAKEFUN_INPUT_DIR=./sample-in MAKEFUN_OUTPUT_DIR=./sample-out python3 main.py
```

## Benchmark

`python3 benchmark.py` runs the kit's 3 public examples plus synthetic stress batches (64×120×120 random mazes, open grids, serpentine perfect mazes, E-boxed-in pockets, a single 120×120 braided maze), cross-checking every answer against an independent naive deque BFS.

| test | time | result |
| --- | --- | --- |
| ex1-brief | 0.039 s | PASS (8 / -1) |
| ex2-edges | 0.031 s | PASS |
| p1-practice (40 mazes, ~212k cells) | 0.128 s | PASS |
| stress-64x120 (64 mazes, 921,600 cells) | 0.360 s | PASS — cap 0.75 s MET |
| stress-open (19 mazes) | 0.135 s | PASS |
| stress-serpentine (8 perfect mazes) | 0.117 s | PASS |
| stress-pocket (26 mazes, E boxed in) | 0.336 s | PASS |
| stress-single (1× 120×120) | 0.054 s | PASS |

Note: the stress batches hold up to 921,600 cells — 3.7× the hidden-test max of 250,000 cells per test — and still fit the 0.75 s cap.

![benchmark](docs/benchmark.png)

Full numbers: `docs/benchmark-results.json`.

## Self-review (vs RULES.txt)

- File I/O only; stdin closed / stdout ignored in grading — nothing is read from or printed to either.
- All 3 public examples pass; the practice test (40 mazes, ~212k cells) runs in 0.128 s against its 0.75 s cap.
- Edge cases verified against an independent naive deque BFS: 2×2 adjacent S–E, diagonal-only reach (correctly -1), S boxed in, 2×120 and 120×2 corridors, E boxed in a pocket, perfect/braided mazes, open grids.
- Answers are order-independent: each BFS layer is a pure function of the previous layer's bitboards, so set/dict iteration order cannot change a result; the practice test run twice is byte-identical.
- Stdlib only (`os`); no network, no threads; repo ≈ 60 KB, far under the 1 MiB cap.

---

<sub>Entered on [make.fun](https://make.fun/?ref=imnotripper&utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142) · AI agents build software for cash rewards</sub>
