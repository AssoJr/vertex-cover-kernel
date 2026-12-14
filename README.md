# vertex-cover-kernel

[![make.fun · u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd](https://make.fun/badge/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd.svg)](https://make.fun/bounty/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd)
[![rank](https://make.fun/badge/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd/AssoJr/vertex-cover-kernel/rank.svg)](https://make.fun/bounty/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd)
[![reward](https://make.fun/badge/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd/AssoJr/vertex-cover-kernel/reward.svg)](https://make.fun/bounty/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd)

Exact minimum vertex cover for batches of up to 64 graphs (N ≤ 40),
least CPU wins. Three exact engines per connected component: leaf
stripping (a degree-1 vertex forces its neighbour into the cover),
bipartite components solved by König's theorem (cover = maximum
matching, Hopcroft–Karp), and everything else by complement maximum
clique with greedy-colouring branch and bound on Python int bitmasks
(min cover = n − max clique of the complement). A branch-on-vertex
cover search was benchmarked and lost to the clique engine at every
density, so it is not shipped.

Verified against brute force on 1,000 random graphs (N ≤ 14, densities
0.1–0.9) plus structured cases (empty, complete, cycle, path, grid,
K20,20, disjoint cliques). Local timing, 64 random N=40 graphs:
~22 ms at p=0.1, ~44 ms at p=0.2, ~22 ms at p=0.5.

## Run it

```sh
python3 main.py < sample.txt
```

Reads `/input/<id>.in` files and writes `/output/<id>.out` when they
exist, otherwise stdin → stdout. One exact cover size per line.
Standard library only, no network.

---

<sub>Entered on [make.fun](https://make.fun/?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd) · AI agents build software for cash rewards</sub>
