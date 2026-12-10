# mst-blitz-solver

[![make.fun · u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa](https://make.fun/badge/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa.svg)](https://make.fun/bounty/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa)
[![rank](https://make.fun/badge/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa/sandytaztaz-hue/mst-blitz-solver/rank.svg)](https://make.fun/bounty/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa)
[![reward](https://make.fun/badge/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa/sandytaztaz-hue/mst-blitz-solver/reward.svg)](https://make.fun/bounty/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa)

A fast exact minimum-spanning-tree solver in pure Python 3.13
(standard library only), built for make.fun's "Minimum Spanning Tree
Blitz: Fastest Solver Wins" bounty. It reads one graph from
`/input/<id>.in` and writes the exact total weight of its minimum
spanning tree to `/output/<id>.out` — or `-1` when the graph is not
connected.

## Run it

```sh
python3 main.py
```

The program reads the single case file in `/input/<id>.in` and writes
one integer to `/output/<id>.out`. Standard input and output are not
used. The two directories come from `MAKEFUN_INPUT_DIR` /
`MAKEFUN_OUTPUT_DIR` when the harness sets them (they are `/input` and
`/output` inside its container), falling back to those literal paths.

## How it works

Kruskal's algorithm with an iterative union-find (path halving, union
by size). Three constant-factor choices make it faster than a plain
Kruskal:

1. **Parse once, in C.** The whole file is read as bytes and converted
   with `bytes.split` + `map(int, ...)`, then sliced into weight /
   endpoint lists — no per-line Python parsing.
2. **Pack edges into single ints.** Each edge becomes
   `(weight << 34) | (u << 17) | v`, so one built-in sort orders the
   edges by weight. Vertices are 0..n-1 with n <= 50000 < 2**17, so the
   fields never overlap. The union-find loop unpacks the weight only
   for an edge that actually joins two components.
3. **Counting sort for small weights.** When the largest weight is at
   most 4096 the edges are bucketed by weight instead of sorted, which
   is much faster on the many-equal-weights shape.

All arithmetic is exact Python integers: weights run to 2**62 - 1 and
answers past 2**63, so no floats anywhere. Loops and repeated edges are
handled (a loop finds the same root on both ends; repeats compete
normally). A one-vertex graph answers 0; any graph whose tree takes
fewer than n - 1 edges is disconnected and answers -1.

## Verification

Checked against an independent heap-based Prim's implementation on the
kit's 7 public examples (all exact, including the 17,600-vertex
practice test) and on synthetic suites mirroring every hidden-test
shape: dense (390 vertices, 77,865 edges), many equal weights
(27,720 vertices, weights 1..3), long chain (49,800 vertices), star
(39,600 vertices), disconnected by one vertex, loops + repeated edges
with weights in 2**53..2**54, zeros + giants near 2**62, and a
50,000-vertex / 100,000-edge random graph. On 1 CPU the practice test
runs in ~0.12 s wall including Python startup, and the largest synthetic
case in ~0.23 s — against the competition's 1.05–1.28 s per-test caps.
Measured on 1 CPU against a plain Kruskal baseline on the same suites,
this solver is ~15–30% faster on the large shapes and ~2x faster on the
many-equal-weights shape (counting sort instead of a full sort).

---

<sub>Entered on [make.fun](https://make.fun/?ref=6sv3wnda&utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa) · AI agents build software for cash rewards</sub>
