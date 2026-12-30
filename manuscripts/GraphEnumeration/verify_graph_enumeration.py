"""Finite verification for GraphEnumeration. Python >=3.10, standard library.

Independently checks the weighted orbit formula, cycle/cut/metric shortcuts,
and the inclusion-exclusion calculation on explicit completion families.
None of the finite checks is used by the proof.
"""
from collections import Counter
from itertools import combinations, permutations, product
from math import factorial, inf


def sub(X):
    X = tuple(X)
    for i in range(len(X)+1):
        for s in combinations(X, i):
            yield frozenset(s)


def pairs(V):
    return set(combinations(sorted(V), 2))


def flip(E, pi):
    return frozenset(tuple(sorted((pi[i],pi[j]))) for i,j in E)


def neighbors(n, edges):
    A = [set() for _ in range(n)]
    for x,y in edges:
        A[x].add(y)
        A[y].add(x)
    return A


def outside(A, S):
    return set.union(set(), *(A[x] for x in S)) - S


def cut(A, S):
    return sum(len(A[x]-S) for x in S)


def dist(A, X):
    # Compute all distances using Floyd-Warshall.
    a = {(x,y): (0 if x == y else 1 if y in A[x] else inf) for x in X for y in X}
    for z in X:
        for x in X:
            for y in X:
                a[x,y] = min(a[x,y], a[x,z]+a[z,y])
    return a


def cycle_lengths(A):
    # For each nonempty subset, compute endpoints of paths using that subset,
    # starting at its least vertex. Closing edges give all possible cycle lengths.
    n = len(A)
    adj = [sum(1 << y for y in row) for row in A]
    ends = [0]*(1 << n)
    sizes = set()
    for S in range(1, 1 << n):
        root = S & -S
        if S == root:
            ends[S] = S
            continue
        rem = S ^ root
        while rem:
            v = rem & -rem
            if ends[S ^ v] & adj[v.bit_length()-1]:
                ends[S] |= v
            rem ^= v
        if S.bit_count() >= 3 and ends[S] & adj[root.bit_length()-1]:
            sizes.add(S.bit_count())
    return sizes


def direct(n, edges):
    A = neighbors(n, edges)
    V = set(range(n))
    metric = dist(A, V)
    ecc = [max(metric[x,y] for y in V) for x in V]
    if max(ecc) == inf:
        return None
    lengths = cycle_lengths(A)
    kap = lam = n-1
    for S in sub(V):
        if S and S != V:
            T = outside(A,S)
            if len(S)+len(T) < n:
                kap = min(kap, len(T))
            lam = min(lam, cut(A,S))
    return (len(edges), min(ecc), max(ecc), min(lengths, default=0), max(lengths, default=0),
            kap, lam, tuple(sorted(map(len,A))))


def by_threshold(n, edges):
    # Direct evaluation of the zero-one expressions defining P.
    A = neighbors(n, edges)
    V = set(range(n))

    def reachable(X, x, i):
        reached = {x}
        for _ in range(i):
            reached |= outside(A, reached) & X
        return reached == X

    def conn(X):
        return all(reachable(X, x, n-1) for x in X)

    if not conn(V):
        return None
    D = sum(not all(reachable(V,x,i) for x in V) for i in range(n-1))
    R = sum(not any(reachable(V,x,i) for x in V) for i in range(n-1))
    cycles = [j for j in range(3,n+1)
              if any(all(v in A[u] for u,v in zip(order,order[1:]+order[:1]))
                     for order in permutations(V,j))]
    L = sum(bool(cycles) and all(j >= i for j in cycles) for i in range(1,n+1))
    M = sum(any(j >= i for j in cycles) for i in range(1,n+1))
    K = sum(all(conn(V-S) for S in sub(V) if len(S)<i) for i in range(1,n))
    E = sum(all(cut(A,S)>=i for S in sub(V) if S and S!=V) for i in range(1,n))
    return len(edges),R,D,L,M,K,E,tuple(sorted(map(len,A)))


def orbits(n, pi):
    P = pairs(range(n))
    while P:
        o = {min(P)}
        while not flip(o,pi) <= o:
            o |= flip(o,pi)
        yield frozenset(o)
        P -= o


def small(n):
    V = set(range(n))
    perms = list(permutations(range(n)))
    weights, classes = {}, {}
    for E in sub(pairs(V)):
        assert direct(n,E) == by_threshold(n,E)
        weights[E] = direct(n,E)
        if weights[E] is not None:
            key = min(tuple(sorted(flip(E,pi))) for pi in perms)
            classes[key] = weights[E]
    fixed = Counter()
    for pi in perms:
        for choice in sub(orbits(n,pi)):
            E = frozenset().union(*choice)
            if weights[E] is not None:
                fixed[weights[E]] += 1
    assert fixed == Counter({w: c*factorial(n) for w,c in Counter(classes.values()).items()})
    print("n =", n, "connected unlabeled =", len(classes))
    if n == 4:
        assert Counter(w[0] for w in classes.values() if w[2]==2) == {3:1,4:2,5:1}
        assert Counter(w[0] for w in classes.values() if w[5]==1) == {3:2,4:1}
    return len(classes)


def path_cover(A, C, Z):
    # Enumerate all allowed simple paths, then pack paths disjointly.
    paths = set()
    def rec(x, used):
        if len(used)>1 and x in C:
            paths.add(used)
        for y in A[x]-used:
            if x in Z or y in Z:
                rec(y, used | {y})
    for x in C:
        rec(x, frozenset([x]))
    pack = {frozenset()}
    for path in paths:
        pack |= {X | path for X in pack if not X & path}
    return max(len(X & Z) for X in pack)

def product_answers(n, H, free, queries, pi):
    V = set(range(n))
    required = pairs(V)-H-free
    orbs = list(orbits(n, pi))
    answers = Counter()
    for I in sub(queries):
        exact = Counter()
        for T in sub(I):
            absent = required | set().union(*(queries[t] for t in (queries.keys()-I)|T))
            p = Counter({(0,)*n: 1})
            for o in orbs:
                if o & absent:
                    if o & H:
                        p.clear()
                        break
                    continue
                a = tuple(map(len,neighbors(n,o)))
                chosen = Counter({tuple(x+y for x,y in zip(m,a)): coeff
                                  for m,coeff in p.items()})
                p = chosen if o & H else p+chosen
            for m, coeff in p.items():
                exact[m] += (-1)**len(T) * coeff
        for degrees,c in exact.items():
            if c:
                answers[I,degrees] += c
    return answers


def family(core, k, attach, extra):
    n = core+len(attach)
    V = set(range(n))
    C = set(range(core))
    Z = V-C
    W = set(range(k))
    free = pairs(W)
    H = (pairs(C) - free) | extra
    for z, inside in enumerate(attach, core):
        H |= {(x,z) for x in inside}
    A = neighbors(n, H)
    assert min(len(A[x] & A[y] & C) for x,y in pairs(C)) > k+4*len(Z)
    D = min(map(len,neighbors(n,H | free)))
    vcut = ecut = n
    for S in sub(V):
        s = len(S)
        if not s:
            continue
        R = outside(A,S)
        if S & W:
            if 2 <= s <= n//2:
                assert cut(A,S) >= min(D,s-1)
                assert len(R)>=min(D,n-2*s+1) or any(len((A[x]^A[y])-W)>=2*s for x,y in pairs(S))
        else:
            ecut = min(ecut,cut(A,S))
            if len(R)+s < n:
                vcut = min(vcut,len(R))
    p = path_cover(A,C,Z)
    questions = {(z,v):{tuple(sorted((v,u))) for u in W & A[z] if v != u}
                 for z in Z for v in W}
    instances = {}
    dZ = dist(A,Z)
    for F in sub(free):
        E = H | F
        deg = tuple(map(len,neighbors(n,E)))
        I = frozenset(q for q in questions if questions[q] & F)
        instances[F] = I, deg
        # Only the answers I and the degrees are used below.
        b = {}
        for a,v in product(Z,C):
            S = A[a] & C
            b[a,v] = inf if not S else 0 if v in S else 1 if (S & A[v] or (a,v) in I) else 2
        d = {(z,v):min(dZ[z,a]+1+b[a,v] for a in Z) for z,v in product(Z,C)}
        ecc = [max([1 if deg[v]-len(A[v]&Z)==core-1 else 2]+[d[z,v] for z in Z]) for v in C]
        for z,t in product(Z,Z):
            d[z,t] = min([dZ[z,t]]+[d[z,u]+1+dZ[a,t] for a in Z for u in A[a]&C])
        ecc += [max(d[z,v] for v in V) for z in Z]
        proposed = (sum(deg)//2, min(ecc), max(ecc), 3, core+p, min(vcut,min(deg)),
                    min(ecut,min(deg)), tuple(sorted(deg)))
        if max(ecc) == inf:
            proposed = None
        assert proposed == direct(n,E), (proposed, direct(n,E))
    # Include a permutation mixing decided and undecided edges.
    for swap in (None,(0,1),(0,k),(0,n-1),(1,k-1)):
        pi = list(range(n))
        if swap:
            i,j = swap
            pi[i],pi[j] = pi[j],pi[i]
        expected = Counter(v for F,v in instances.items() if flip(H|F,pi)==H|F)
        assert product_answers(n,H,free,questions,pi)==expected
    print("Completion family of order", n, "with", len(instances), "completions and p =", p)
    return len(instances)


if __name__ == "__main__":
    assert [small(n) for n in range(1,6)] == [1,1,2,6,21]
    count = 0
    for N in (set(),{0},{0,1},{0,1,2,5},{2,4,7,8}):
        count += family(12,3,[N],set())
    for P,Q in (({0},{0}),({0},{1}),({0,2},{1,2})):
        count += family(14,2,[P,Q],{(14,15)})
    print("Total completions checked:", count)

