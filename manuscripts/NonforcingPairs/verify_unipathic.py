"""Independent finite checks for Sections 5 and 6 of NonforcingPairs.

Uses only the standard Python library. The proofs are independent of this script.
All arcs are forward in a fixed topological ordering. Every DAG is isomorphic
to at least one of these labeled DAGs.
"""
from itertools import combinations
from collections import Counter


def subsets(edges):
    edges = sorted(edges)
    for r in range(len(edges) + 1):
        for s in combinations(edges, r):
            yield frozenset(s)


def paths(n, graph):
    """Dynamic programming counts paths, including single-vertex paths."""
    a = [[int(i == j) for j in range(n)] for i in range(n)]
    for i in reversed(range(n)):
        for j in range(i + 1, n):
            if (i, j) in graph:
                for k in range(j, n):
                    a[i][k] += a[j][k]
    return a


def check(n, D, count):
    order = paths(n, D)
    if any(order[x][u] and order[u][v] and order[v][y] and (u, v) not in D
           for x, y in D for u, v in combinations(range(n), 2)):
        return
    count["hosts"] += 1
    J = {((a, b), (b, c)) for a, b, c in combinations(range(n), 3)
         if {(a, b), (b, c), (a, c)} <= D}
    t4 = {((a, b), (c, d)) for a, b, c, d in combinations(range(n), 4)
          if set(combinations((a, b, c, d), 2)) <= D}
    U, independent, one_edge = set(), set(), set()
    maximal = set()
    for H in subsets(D):
        count["subgraphs"] += 1
        p = paths(n, H)
        valid = all(p[x][y] <= 1 for x, y in D)
        # Cover graph and chain intervals determined solely from reachability.
        covers = {(a, b) for a, b in combinations(range(n), 2) if p[a][b]
                  and not any(p[a][z] and p[z][b] for z in range(a+1, b))}
        chains = all(p[u][v] for a, b in D for u, v in combinations(range(a, b+1), 2)
                     if p[a][u] and p[u][b] and p[a][v] and p[v][b])
        assert valid == (H == covers and chains)
        if valid:
            U.add(H)
            blocked = all(p[a][b] or any(p[x][a] and p[b][y] and p[x][y] for x, y in D)
                          for a, b in D)
            if blocked:
                maximal.add(H)
        conflicts = sum(e in H and f in H for e, f in J)
        if conflicts == 0:
            independent.add(H)
        if conflicts == 1:
            one_edge.add(H)
    assert maximal == {H for H in U if not any(H | {e} in U for e in D - H)}
    alpha = max(map(len, independent))
    assert alpha == max(map(len, U))
    largest = {H for H in U if len(H) == alpha}
    type1 = {H for H in largest if any(e in H and f in H for e, f in J)}
    type2 = {H for H in largest - type1 if any(e in H and f in H for e, f in t4)}
    assert bool(type1) == any(len(H) > alpha for H in one_edge)
    nbr = {e: {e} for e in D}
    for e, f in J:
        nbr[e].add(f)
        nbr[f].add(e)
    assert bool(type2) == any(max(len(I) for I in independent if not I & (nbr[e] | nbr[f]))
                              == alpha - 2 for e, f in t4)
    count["hosts with Type 1"] += bool(type1)
    count["hosts with Type 2"] += bool(type2)
    rep = list(range(n))
    for a, b in D:
        old = rep[b]
        rep = [rep[a] if t == old else t for t in rep]
    r = n - len(set(rep))
    assert all(r <= len(H) <= (r+1)**2 // 4 for H in maximal)
    if len(D) == n*(n-1)//2:
        assert {len(H) for H in maximal} == set(range(n-1, n*n//4 + 1))


def words(n):
    z = n//2
    word = [0] + [1]*(n-z-1) + [0]*(z-1) + [1]
    sizes = []
    while True:
        H = {(x, y) for x, y in combinations(range(n), 2) if not word[x] and word[y]}
        assert not any((a, b) in H and (b, c) in H for a, b, c in combinations(range(n), 3))
        for a, b in combinations(range(n), 2):
            if (a, b) not in H:
                x = a if not word[a] else 0
                y = b if word[b] else n-1
                assert (x, y) in H
                assert x == a or (x, a) in H
                assert y == b or (b, y) in H
        sizes.append(len(H))
        for i in range(1, n-2):
            if word[i:i+2] == [1, 0]:
                word[i:i+2] = [0, 1]
                break
        else:
            break
    assert sizes == list(range(n-1, n*n//4+1))


if __name__ == "__main__":
    count = Counter()
    for n in range(1, 6):
        for D in subsets(combinations(range(n), 2)):
            check(n, D, count)
    for n in range(2, 25):
        words(n)
    print("DAG and subgraph checks through order 5:", dict(count))
    print("All sizes via binary words through order 24: OK")

