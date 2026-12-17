"""Fastest Python 3.13 maze shortest-path solver.

Reads every maze in the single /input/<id>.in file (mazes separated by one
empty line) and writes one answer per maze to /output/<id>.out: the number
of 4-directional moves in a shortest path from S to E, or -1 if E cannot
be reached. MAKEFUN_INPUT_DIR / MAKEFUN_OUTPUT_DIR override the folders
(grade-local's process driver).

Method: bidirectional breadth-first search, one whole level at a time,
always expanding the smaller frontier. The maze is flattened into one
bytearray with stride C+1 (the newline column becomes wall, so left/right
moves can never wrap) plus a wall row above and below. Cells are encoded
0 = open and unvisited, 1 = reached from S, 2 = reached from E, 35 = wall,
so the hot loop is four unrolled neighbour checks on plain ints: no
coordinate pairs, no dicts or sets, no distance array. The first time a
level expansion touches a cell the other side has reached, the two level
depths plus one is the shortest path length (any shorter path would have
produced a cell reached by both sides in an earlier level). If either
frontier empties first, there is no path -- which also ends no-path mazes
as soon as the smaller enclosed region is exhausted.

Two exact shortcuts run before the search: a one-row or one-column maze
is a straight corridor (blocked iff a wall sits between S and E), and a
maze with no walls at all has the Manhattan distance as its answer.
"""

import os

# Translate table: '.'/'S'/'E' -> 0 (open), everything else -> 35 (wall).
_TRANS = bytes(0 if i in (46, 83, 69) else 35 for i in range(256))


def solve(m):
    """Shortest S->E path length in one maze (bytes, no trailing newline)."""
    nl = m.find(b"\n")
    cols = nl if nl >= 0 else len(m)
    stride = cols + 1
    s = m.find(b"S")
    e = m.find(b"E")

    if nl < 0:  # one row: a straight corridor
        lo, hi = (s, e) if s < e else (e, s)
        return hi - lo if b"#" not in m[lo:hi] else -1
    if cols == 1:  # one column: cells sit every second byte
        lo, hi = (s, e) if s < e else (e, s)
        return (hi - lo) // 2 if b"#" not in m[lo:hi:2] else -1
    if b"#" not in m:  # no walls: Manhattan distance
        return abs(s // stride - e // stride) + abs(s % stride - e % stride)

    wall_row = b"#" * stride
    grid = bytearray(wall_row + m.translate(_TRANS) + b"#" + wall_row)
    s += stride
    e += stride
    grid[s] = 1
    grid[e] = 2
    front_s = [s]
    front_e = [e]
    depth_s = 0
    depth_e = 0
    w = stride
    g = grid

    while front_s and front_e:
        if len(front_s) <= len(front_e):
            new = []
            append = new.append
            for x in front_s:
                n = x - 1
                v = g[n]
                if v == 0:
                    g[n] = 1
                    append(n)
                elif v == 2:
                    return depth_s + depth_e + 1
                n = x + 1
                v = g[n]
                if v == 0:
                    g[n] = 1
                    append(n)
                elif v == 2:
                    return depth_s + depth_e + 1
                n = x - w
                v = g[n]
                if v == 0:
                    g[n] = 1
                    append(n)
                elif v == 2:
                    return depth_s + depth_e + 1
                n = x + w
                v = g[n]
                if v == 0:
                    g[n] = 1
                    append(n)
                elif v == 2:
                    return depth_s + depth_e + 1
            front_s = new
            depth_s += 1
        else:
            new = []
            append = new.append
            for x in front_e:
                n = x - 1
                v = g[n]
                if v == 0:
                    g[n] = 2
                    append(n)
                elif v == 1:
                    return depth_s + depth_e + 1
                n = x + 1
                v = g[n]
                if v == 0:
                    g[n] = 2
                    append(n)
                elif v == 1:
                    return depth_s + depth_e + 1
                n = x - w
                v = g[n]
                if v == 0:
                    g[n] = 2
                    append(n)
                elif v == 1:
                    return depth_s + depth_e + 1
                n = x + w
                v = g[n]
                if v == 0:
                    g[n] = 2
                    append(n)
                elif v == 1:
                    return depth_s + depth_e + 1
            front_e = new
            depth_e += 1
    return -1


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    name = sorted(n for n in os.listdir(in_dir) if n.endswith(".in"))[0]
    with open(os.path.join(in_dir, name), "rb") as fh:
        data = fh.read()
    mazes = data.rstrip(b"\n").split(b"\n\n") if data.strip() else []
    answers = "\n".join(str(solve(maze)) for maze in mazes)
    with open(os.path.join(out_dir, name[:-3] + ".out"), "w") as fh:
        fh.write(answers + "\n" if answers else "")


main()
