"""Minimum spanning tree, exact and fast.

Reads one graph from /input/<id>.in (the only file in /input) and writes
the exact total weight of its minimum spanning tree to /output/<id>.out,
or -1 when the graph is not connected. Standard input is closed and
standard output is not read, so this program writes the file and prints
nothing. The harness hands the two directories over as
MAKEFUN_INPUT_DIR / MAKEFUN_OUTPUT_DIR, which are /input and /output
inside its container and host staging directories under its local
process driver, so the program reads those variables and falls back to
the literal paths when they are unset.

Method: Kruskal's algorithm with an iterative union-find (path halving,
union by size). The whole input is parsed at once with the C-level
bytes.split + map(int, ...), then every edge is packed into a single
integer, (weight << 34) | (u << 17) | v, so one built-in sort orders the
edges by weight with no per-edge Python comparison code. Vertices are
numbered 0..n-1, n <= 50000 < 2**17, so the packing never overlaps.
Weights run to 2**62 - 1 and the answer past 2**63, so all arithmetic is
exact Python integers: no floats anywhere, no truncation.

When every weight is small (max weight <= 4096) the edges are bucketed
by weight instead of sorted, which is much faster on the many-equal-
weights shape. Loops (u == v) are skipped by the union-find itself:
both ends find the same root. Repeated edges are kept and compete
normally. A graph of one vertex answers 0; any graph whose tree takes
fewer than n - 1 edges is disconnected and answers -1, including a
vertex that appears on no edge at all.
"""

import os


def _solve_counting(n, ws, us, vs, mx):
    """Kruskal over edges bucketed by weight; fastest when mx is small."""
    buckets = [[] for _ in range(mx + 1)]
    for w, u, v in zip(ws, us, vs):
        buckets[w].append((u << 17) | v)
    par = list(range(n))
    sz = [1] * n
    total = 0
    taken = 0
    need = n - 1
    for w, bucket in enumerate(buckets):
        for k in bucket:
            u = k >> 17
            v = k & 0x1FFFF
            ru = u
            while par[ru] != ru:
                par[ru] = par[par[ru]]
                ru = par[ru]
            rv = v
            while par[rv] != rv:
                par[rv] = par[par[rv]]
                rv = par[rv]
            if ru != rv:
                if sz[ru] < sz[rv]:
                    ru, rv = rv, ru
                par[rv] = ru
                sz[ru] += sz[rv]
                total += w
                taken += 1
                if taken == need:
                    return total
    return total if taken == need else -1


def _solve_sorted(n, ws, us, vs):
    """Kruskal over edges packed into single ints and sorted by weight."""
    keys = [(w << 34) | (u << 17) | v for w, u, v in zip(ws, us, vs)]
    keys.sort()
    par = list(range(n))
    sz = [1] * n
    total = 0
    taken = 0
    need = n - 1
    for k in keys:
        u = (k >> 17) & 0x1FFFF
        v = k & 0x1FFFF
        ru = u
        while par[ru] != ru:
            par[ru] = par[par[ru]]
            ru = par[ru]
        rv = v
        while par[rv] != rv:
            par[rv] = par[par[rv]]
            rv = par[rv]
        if ru != rv:
            if sz[ru] < sz[rv]:
                ru, rv = rv, ru
            par[rv] = ru
            sz[ru] += sz[rv]
            total += k >> 34
            taken += 1
            if taken == need:
                break
    return total if taken == need else -1


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    in_name = os.listdir(in_dir)[0]
    with open(in_dir + "/" + in_name, "rb") as f:
        data = f.read()
    nums = list(map(int, data.split()))
    n = nums[0]
    if n == 1:
        ans = 0
    else:
        ws = nums[4::3]
        us = nums[2::3]
        vs = nums[3::3]
        mx = max(ws) if ws else 0
        if mx <= 4096:
            ans = _solve_counting(n, ws, us, vs, mx)
        else:
            ans = _solve_sorted(n, ws, us, vs)
    out_name = in_name[:-3] + ".out" if in_name.endswith(".in") \
        else in_name + ".out"
    os.makedirs(out_dir, exist_ok=True)
    with open(out_dir + "/" + out_name, "w") as f:
        f.write(str(ans))
        f.write("\n")


if __name__ == "__main__":
    main()
