#!/usr/bin/env python3
"""64-Maze Blitz — fastest Python solver (make.fun).

Bit-parallel BFS: each maze row is one Python big-int bitboard (bit set =
open cell). One BFS layer expands a whole row per integer op — shifts for
left/right, the neighbouring rows' frontiers for up/down — so a 120-wide
row costs a handful of big-int ops instead of 120 per-cell steps.

Two accelerators on top:
  * Active rows only: each layer touches the rows holding frontier bits
    plus their neighbours, never the whole grid. A serpentine corridor
    keeps ~2-3 active rows per layer instead of 120.
  * Corridor fast path: when the frontier collapses to a single cell, walk
    the corridor directly (one neighbour at a time) instead of paying a
    full bitboard layer per step — the spiral/serpentine tests have
    answers up to ~4,000 steps.

File I/O only: reads /input/<id>.in, writes /output/<id>.out.
"""

import os

INF_NEG = -1


def solve_one(open_rows, R, C, sr, sc, er, ec):
    """Fewest steps from S to E in one maze, or -1. open_rows[r] is the
    bitboard of open cells in row r (bit C-1-c = column c)."""
    sbit = 1 << (C - 1 - sc)
    ebit = 1 << (C - 1 - ec)
    visited = [0] * R
    visited[sr] = sbit
    frontier = {sr: sbit}
    active = {sr}
    steps = 0
    walk_armed = True
    while frontier:
        # --- corridor fast path: a lone frontier cell walks the corridor.
        # After a walk ends at a junction we fall back to one BFS layer
        # first (walk_armed off for that layer), or the walk would
        # re-trigger on the same cell forever.
        if walk_armed and len(frontier) == 1:
            r, bits = next(iter(frontier.items()))
            if bits.bit_count() == 1:
                c = C - 1 - (bits.bit_length() - 1)
                cur_steps = steps
                while True:
                    # E next door?
                    if r == er and c + 1 == ec:
                        return cur_steps + 1
                    if r == er and c - 1 == ec:
                        return cur_steps + 1
                    if c == ec and r + 1 == er:
                        return cur_steps + 1
                    if c == ec and r - 1 == er:
                        return cur_steps + 1
                    nxt = []
                    if c > 0 and (open_rows[r] >> (C - c)) & 1 \
                            and not (visited[r] >> (C - c)) & 1:
                        nxt.append((r, c - 1))
                    if c + 1 < C and (open_rows[r] >> (C - 2 - c)) & 1 \
                            and not (visited[r] >> (C - 2 - c)) & 1:
                        nxt.append((r, c + 1))
                    if r > 0 and (open_rows[r - 1] >> (C - 1 - c)) & 1 \
                            and not (visited[r - 1] >> (C - 1 - c)) & 1:
                        nxt.append((r - 1, c))
                    if r + 1 < R and (open_rows[r + 1] >> (C - 1 - c)) & 1 \
                            and not (visited[r + 1] >> (C - 1 - c)) & 1:
                        nxt.append((r + 1, c))
                    if len(nxt) == 1:
                        r, c = nxt[0]
                        visited[r] |= 1 << (C - 1 - c)
                        cur_steps += 1
                        continue
                    if len(nxt) == 0:
                        return -1
                    # junction: back to bitboard BFS from this cell
                    bit = 1 << (C - 1 - c)
                    frontier = {r: bit}
                    active = {r}
                    steps = cur_steps
                    walk_armed = False
                    break
                continue
        steps += 1
        walk_armed = True
        new_frontier = {}
        cand = set(active)
        for r in active:
            if r > 0:
                cand.add(r - 1)
            if r + 1 < R:
                cand.add(r + 1)
        for r in cand:
            f = frontier.get(r, 0)
            up = frontier.get(r - 1, 0) if r > 0 else 0
            down = frontier.get(r + 1, 0) if r + 1 < R else 0
            new = ((f << 1) | (f >> 1) | up | down) \
                & open_rows[r] & ~visited[r]
            if new:
                if r == er and (new & ebit):
                    return steps
                visited[r] |= new
                new_frontier[r] = new
        if not new_frontier:
            return -1
        frontier = new_frontier
        active = set(new_frontier)
    return -1


def solve(tokens):
    t = int(tokens[0])
    idx = 1
    out = []
    for _ in range(t):
        r = int(tokens[idx])
        c = int(tokens[idx + 1])
        idx += 2
        open_rows = [0] * r
        sr = sc = er = ec = -1
        for row in range(r):
            line = tokens[idx]
            idx += 1
            bits = 0
            for ch in line:
                bits = (bits << 1) | (ch != "#")
            open_rows[row] = bits
            j = line.find("S")
            if j >= 0:
                sr, sc = row, j
            j = line.find("E")
            if j >= 0:
                er, ec = row, j
        out.append(str(solve_one(open_rows, r, c, sr, sc, er, ec)))
    return out


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    names = os.listdir(in_dir)
    name = next(n for n in names if n.endswith(".in"))
    with open(os.path.join(in_dir, name), "rb") as f:
        data = f.read()
    ans = solve(data.decode("ascii").split())
    out_id = name[:-3] if name.endswith(".in") else name
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, out_id + ".out"), "w") as f:
        f.write("\n".join(ans))
        f.write("\n")


if __name__ == "__main__":
    main()
