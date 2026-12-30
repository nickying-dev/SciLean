"""Exact finite checks of the two characterizations in Contrasts.tex.

Run with Python 3.10 or later.  No external libraries are needed.
The finite families checked here are not used in the proofs.
"""
from itertools import combinations, product
from math import gcd
from collections import Counter


def line(x):
    a = tuple(x)
    d = gcd(*a)
    if not d:
        return None
    if next(i for i in a if i) < 0:
        d = -d
    return tuple(i // d for i in a)


def mul(u, v):
    return tuple(x * y for x, y in zip(u, v))


def supp(u):
    return frozenset(i for i, x in enumerate(u) if x)


def test(weights, bound):
    n = len(weights)
    one = (1,) * n
    dot = lambda u, v: sum(w*x*y for w, x, y in zip(weights, u, v))
    def bases(part, rest):
        if len(part) == n-1:
            yield part
        for j, u in enumerate(rest):
            if len(part) + len(rest)-j < n-1:
                break
            tail = [x for x in rest[j+1:] if dot(x, u) == 0]
            yield from bases(part+(u,), tail)
    def check_lines(L):
        vec = set(line(v) for v in L if dot(one, v) == 0) - {None}
        return all(dot(x,y) == 0 for x,y in combinations(vec, 2))
    def lists(C):
        pairs = all(check_lines([u]+[mul(u,v) for v in C if u != v]) for u in C)
        triples = all(check_lines([u,v]+[mul(mul(u,v),w) for w in C if w not in (u,v)])
                      for u,v in combinations(C,2))
        all_mean_zero = all(dot(mul(u,v), w) == 0 for u,v,w in combinations(C,3))
        return pairs and triples, pairs and triples and all_mean_zero
    def structure(C):
        S = {supp(u) for u in C}
        nested = all(not (A&B) or A<=B or B<=A for A,B in combinations(S,2))
        if not nested:
            return False, False
        weak = True
        for A in S:
            directions = {line(u[i] for i in sorted(A)) for u in C+(one,)}-{None}
            weak &= len(directions) == len(A)
            if sum(all(y) for y in directions) >= 3:
                weak &= all(len({abs(v) for v in u if v})==1 for u in C if supp(u)==A)
        tree = S.union({frozenset([i]) for i in range(n)})
        strong = len(S)==n-1 and frozenset(range(n)) in S
        for u in C:
            A = supp(u)
            children = [B for B in tree if B<A and not any(B<D<A for D in tree)]
            strong &= len(children)==2 and all(len({u[i] for i in B})==1 for B in children)
        return weak, strong
    lines = sorted({line(u) for u in product(range(-bound,bound+1),repeat=n)
                    if dot(u,one)==0} - {None})
    counts = Counter()
    for C in bases((), lines):
        left, right = lists(C), structure(C)
        assert left == right, (weights,C,left,right)
        counts[left] += 1
    print(f"weights={weights} bound={bound} bases={sum(counts.values())} "
          f"both={counts[True,True]} weak_only={counts[True,False]} "
          f"neither={counts[False,False]}")


if __name__ == '__main__':
    for n,b in [(2,3),(3,5),(4,5),(5,3),(6,2)]:
        test((1,)*n,b)
    for p in [(1,1,2,2),(1,2,3,4),(1,1,2,2,2)]:
        test(p,4)

