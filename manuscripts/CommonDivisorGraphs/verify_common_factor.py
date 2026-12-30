"""Small independent checks for Induced Subgraphs of Common Factor Graphs.
Standard Python 3.10+, no input, no external packages. The proofs do not
depend on these finite tests.
"""
from itertools import combinations, permutations
from math import gcd, prod
from random import Random


def get_primes(t):
    ps = []
    i = 2
    while len(ps) < t:
        if all(i % p for p in ps if p * p <= i):
            ps.append(i)
        i += 1
    return ps


P = get_primes(1250)


def direct(n, k, cycle):
    """Search directly in the host on [2,k] without using a factorization."""
    adj = {u: {v for v in range(2, k + 1)
               if u != v and gcd(u, v) > 1} for u in range(2, k + 1)}

    def extend(path):
        if len(path) == n:
            return path
        allowed = adj[path[-1]].difference(path)
        if cycle and len(path) == n-1:
            allowed &= adj[path[0]]
            forbidden = path[1:-1]
        else:
            forbidden = path[:-1]
        for v in forbidden:
            allowed -= adj[v]
        for v in sorted(allowed):
            yes = extend(path + [v])
            if yes:
                return yes

    return next((a for v in adj if (a := extend([v]))), None)


def paths_cycles():
    for m in range(2, 10):
        for cycle in (False, True):
            if cycle and m < 4:
                continue
            formula = max(P[i - 1 + cycle]*P[m-i] for i in range(1, (m-cycle)//2+1))
            actual = min(max(a[j]*a[j+1] for j in range(-int(cycle), m-1))
                         for a in permutations(P[:m]))
            assert formula == actual
            n = m if cycle else m + 1
            if m <= 6:
                labels = direct(n, formula, cycle)
                assert labels and not direct(n, formula - 1, cycle)
            else:
                labels = "edge permutations only"
            print(("C" if cycle else "P")+str(n), formula, labels)


def edges(q):
    return set(combinations(sorted(q), 2))


def partition_test(n, E, T):
    """T is the initial list of edge-disjoint triangles."""
    V = set(range(n))
    J = E.copy()
    for t in T:
        assert edges(t) <= J
        J -= edges(t)
    N = [set() for v in V]
    for u, v in J:
        N[u].add(v)
        N[v].add(u)
    assert not any(N[u] & N[v] for u, v in J)
    U = {u for u in V if 5*len(N[u]) > 4*n} if max(map(len, N))*10 > 9*n else set()
    W = V-U
    R = []
    for q in T:
        if len(U & q) < 2:
            R.append(q)
        else:
            R.extend(set(e) for e in edges(q) if set(e) & W)
    for u, v in sorted(E & edges(U)):
        x = min(N[u] & N[v])
        N[u].remove(x)
        N[v].remove(x)
        J.remove(tuple(sorted((u, x))))
        J.remove(tuple(sorted((v, x))))
        R.append({u, v, x})
    R.extend(set(e) for e in J)
    assert all(q & W for q in R)
    assert sum(len(edges(q)) for q in R) == len(E)
    assert set().union(*(edges(q) for q in R)) == E
    assert all(sum(v in q for q in R)*20 <= 19*n for v in W)
    assert all(sum(v in q for q in R) >= 2 for v in U)
    # Transfer any fixed assignment on the complete bipartite graph.
    a = {(u,w): P[i] for i,(u,w) in enumerate((u,w) for u in U for w in W)}
    L = [1]*n
    fresh = iter(P[len(a):])
    for q in R:
        p = min(a[u,w] for u in q & U for w in q & W) if q & U else next(fresh)
        for v in q:
            L[v] *= p
    for w in W:
        L[w] *= next(fresh)
    for u in U:
        assert L[u] <= prod(a[u,w] for w in W)
    assert len(set(L)) == n and min(L) > 1
    assert {(u,v) for u,v in combinations(range(n),2) if gcd(L[u],L[v])>1} == E
    return len(U)


def test_partition():
    rng = Random(446)
    n = 5
    seq = list(combinations(range(n),2))
    for bits in range(1 << len(seq)):
        E = {e for i,e in enumerate(seq) if bits >> i & 1}
        J = E.copy()
        T = []
        for t in combinations(range(n),3):
            if edges(t) <= J:
                T.append(set(t))
                J -= edges(t)
        partition_test(n,E,T)
    print("All 1024 labeled graphs on 5 vertices passed.")
    # Force both sorts of triangles removed by the proof and >=2 high vertices.
    for i in range(50):
        n = 100
        a = 4 + i % 4
        U,W = set(range(a)),set(range(a,n))
        T = [{0,1,2}]
        E = {(u,w) for u in U for w in W} | edges(T[0])
        for u,v in sorted(edges(U)-edges(T[0])):
            if (u == 0 and v == 3) or rng.random() < .55:
                E.add((u,v))
                T.append({u,v,a+len(T)})
        assert partition_test(n,E,T) == a
    print("50 constructed 100-vertex graphs with 4 to 7 high vertices passed.")


if __name__ == "__main__":
    paths_cycles()
    test_partition()

