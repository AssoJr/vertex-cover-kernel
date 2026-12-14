#!/usr/bin/env python3
"""Exact minimum vertex cover, least CPU wins.

Own method, three exact engines picked per connected component:
  * leaf stripping (a degree-1 vertex forces its neighbour in),
  * bipartite components -> Koenig: cover = maximum matching
    (Hopcroft-Karp),
  * everything else -> complement maximum clique with greedy-colouring
    branch and bound (Tomita-style MCQ on Python int bitmasks),
    since min vertex cover = n - max independent set
    = n - max clique of the complement.

Input:  /input/<id>.in files if present, else stdin.
        Line 1: T.  Each graph: 'N M' then M lines 'u v'.
Output: /output/<id>.out per input file, else stdout.
        One integer (exact cover size) per line.
Standard library only, no network.
"""
import os
import sys
from collections import deque


def max_matching(adj, left, n):
    """Hopcroft-Karp. adj: full adjacency bitmasks; left: vertices of
    one colour class. Returns matching size."""
    pair_u = {}
    pair_v = {}
    dist = {}

    def bfs():
        q = deque()
        for u in left:
            if u not in pair_u:
                dist[u] = 0
                q.append(u)
            else:
                dist[u] = -1
        found = False
        while q:
            u = q.popleft()
            m = adj[u]
            while m:
                b = m & -m
                v = b.bit_length() - 1
                m ^= b
                pu = pair_v.get(v, -1)
                if pu == -1:
                    found = True
                elif dist[pu] < 0:
                    dist[pu] = dist[u] + 1
                    q.append(pu)
        return found

    def dfs(u):
        m = adj[u]
        while m:
            b = m & -m
            v = b.bit_length() - 1
            m ^= b
            pu = pair_v.get(v, -1)
            if pu == -1 or (dist[pu] == dist[u] + 1 and dfs(pu)):
                pair_u[u] = v
                pair_v[v] = u
                return True
        dist[u] = -1
        return False

    matching = 0
    while bfs():
        for u in left:
            if u not in pair_u and dfs(u):
                matching += 1
    return matching


def max_clique_size(comp_adj, verts):
    """Maximum clique of the graph given by complement adjacency
    bitmasks comp_adj (indexed by original vertex id), restricted to
    verts. Greedy-colouring branch and bound."""
    # Order by complement degree descending: dense core first gives a
    # strong colouring bound early.
    verts = sorted(verts, key=lambda v: -comp_adj[v].bit_count())
    best = [0]

    # Greedy clique lower bound to start pruning immediately.
    cand = 0
    for v in verts:
        cand |= 1 << v
    size = 0
    while cand:
        # pick vertex with most neighbours inside cand
        bv, bd = -1, -1
        m = cand
        while m:
            b = m & -m
            v = b.bit_length() - 1
            m ^= b
            d = (comp_adj[v] & cand).bit_count()
            if d > bd:
                bv, bd = v, d
        size += 1
        cand &= comp_adj[bv]
    best[0] = size

    def colour_sort(P):
        """Greedy colouring of candidate list P (vertex ids) using
        bitmask colour classes. Same colour = independent set in the
        complement graph. Returns (order, colours), colours ascending,
        so the last vertex carries the strongest bound."""
        classes = []          # bitmask per colour class
        coloured = []
        for v in P:
            nav = comp_adj[v]
            for i, cmask in enumerate(classes):
                if not nav & cmask:
                    classes[i] = cmask | (1 << v)
                    coloured.append((i + 1, v))
                    break
            else:
                classes.append(1 << v)
                coloured.append((len(classes), v))
        coloured.sort()
        return [v for _, v in coloured], [c for c, _ in coloured]

    def expand(depth, P):
        order, colours = colour_sort(P)
        for i in range(len(order) - 1, -1, -1):
            if depth + colours[i] <= best[0]:
                return
            v = order[i]
            nav = comp_adj[v]
            new_p = [x for x in order[:i] if (nav >> x) & 1]
            if new_p:
                expand(depth + 1, new_p)
            elif depth + 1 > best[0]:
                best[0] = depth + 1

    expand(0, verts)
    return best[0]


def component_cover(adj, verts):
    """Exact min vertex cover of one connected component."""
    if len(verts) == 1:
        return 0
    # Bipartite test + colour classes via BFS.
    colour = {verts[0]: 0}
    q = deque([verts[0]])
    bip = True
    while q and bip:
        u = q.popleft()
        m = adj[u]
        while m:
            b = m & -m
            v = b.bit_length() - 1
            m ^= b
            if v not in colour:
                colour[v] = colour[u] ^ 1
                q.append(v)
            elif colour[v] == colour[u]:
                bip = False
                break
    if bip:
        left = [v for v in verts if colour[v] == 0]
        return max_matching(adj, left, len(verts))
    # Complement adjacency within the component.
    mask = 0
    for v in verts:
        mask |= 1 << v
    comp_adj = [0] * (max(verts) + 1)
    for v in verts:
        comp_adj[v] = mask & ~adj[v] & ~(1 << v)
    return len(verts) - max_clique_size(comp_adj, verts)


def min_vertex_cover(n, adj):
    """Exact size: strip leaves, split components, solve each."""
    adj = adj[:]
    alive = (1 << n) - 1
    cover = 0
    # Leaf stripping: degree-1 vertex -> neighbour must be in cover.
    changed = True
    while changed:
        changed = False
        m = alive
        while m:
            b = m & -m
            v = b.bit_length() - 1
            m ^= b
            if not (alive >> v) & 1:
                continue
            nbrs = adj[v] & alive
            if nbrs == 0:
                alive &= ~b
                changed = True
            elif nbrs & (nbrs - 1) == 0:
                u = nbrs.bit_length() - 1
                cover += 1
                alive &= ~(1 << u) & ~b
                changed = True
    # Connected components of what remains.
    while alive:
        seed = (alive & -alive).bit_length() - 1
        comp = []
        stack = [seed]
        seen = 1 << seed
        while stack:
            u = stack.pop()
            comp.append(u)
            nbrs = adj[u] & alive & ~seen
            while nbrs:
                b = nbrs & -nbrs
                seen |= b
                stack.append(b.bit_length() - 1)
                nbrs ^= b
        alive &= ~seen
        cover += component_cover(adj, comp)
    return cover


def solve(data):
    nums = list(map(int, data.split()))
    if not nums:
        return ""
    it = iter(nums)
    t = next(it)
    out = []
    for _ in range(t):
        try:
            n = next(it)
            m = next(it)
        except StopIteration:
            break
        adj = [0] * n
        for _ in range(m):
            u = next(it)
            v = next(it)
            if u != v:
                adj[u] |= 1 << v
                adj[v] |= 1 << u
        out.append(str(min_vertex_cover(n, adj)))
    return "\n".join(out) + ("\n" if out else "")


def main():
    in_dir = "/input"
    files = []
    if os.path.isdir(in_dir):
        files = sorted(f for f in os.listdir(in_dir) if f.endswith(".in"))
    if files:
        os.makedirs("/output", exist_ok=True)
        for f in files:
            with open(os.path.join(in_dir, f), "rb") as fh:
                result = solve(fh.read())
            with open(os.path.join("/output", f[:-3] + ".out"), "w") as fh:
                fh.write(result)
    else:
        sys.stdout.write(solve(sys.stdin.buffer.read()))


if __name__ == "__main__":
    main()
