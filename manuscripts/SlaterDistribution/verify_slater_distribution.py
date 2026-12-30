"""Check the Slater distribution formulas with the Python standard library.

The default run handles k=1,2,3. Use --four for the optional longer k=4 run.
The proof does not use this computation.
"""
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations, permutations
from math import comb, factorial
import sys


def subsets(V):
    V = tuple(V)
    for k in range(len(V)+1):
        yield from combinations(V,k)


def ordered_weight(n, E):
    """Return (number of Slater orders, automorphism order) when id is optimal."""
    if any(i+1 == j for i,j in E):
        return None
    pred = [(1<<i)-1 for i in range(n)]
    for i,j in E:
        pred[i] |= 1<<j
        pred[j] ^= 1<<i
    p = h = 0
    order = []

    def visit(left, budget):
        nonlocal p, h
        if not left:
            if budget:
                return False
            p += 1
            if all(pred[order[i]] >> order[j] & 1 for i,j in E):
                # The order has exactly |E| backward pairs, so containment suffices.
                h += 1
            return True
        candidates = left
        while candidates:
            bit = candidates & -candidates
            candidates -= bit
            v = bit.bit_length()-1
            step = (pred[v] & left).bit_count()
            if step <= budget:
                order.append(v)
                if not visit(left ^ bit, budget-step):
                    return False
                order.pop()
        return True

    if visit((1<<n)-1, len(E)):
        assert h and p % h == 0 and p <= 3**len(E)
        return p, h
    return None


def coefficients(k):
    """Count endpoint patterns together with all gap vectors of total <=2k.

    After summing over all gap vectors of a given total, the difference
    operator corresponds to multiplication by (1-z)^(r-1).
    """
    sums = defaultdict(Counter)
    checked = 0
    for n in range(2,4*k+1):
        arcs = [(a,b) for a,b in combinations(range(n),2) if a+1 != b]
        for E in combinations(arcs,k):
            if E[0][0] != 0 or not any(b == n-1 for a,b in E):
                continue
            r = len({v for pair in E for v in pair})
            if n-r > 2*k:
                continue
            ans = ordered_weight(n,E)
            checked += 1
            if ans:
                sums[r,n-r][ans] += 1
    C = {}
    for r in range(2,2*k+1):
        for j in range(2*k+1):
            c = Counter()
            for d in range(1+min(j,r-1)):
                for pair,count in sums[r,j-d].items():
                    c[pair] += count*(-1)**d * comb(r-1,d)
            c = {pair:value for pair,value in c.items() if value}
            if c:
                C[r,j] = c
    print("k =", k, "templates tested after adjacent-pair pruning =", checked, flush=True)
    return C


def formula(k, C, n):
    labeled, unlabeled = Counter(), Counter()
    for (r,j), terms in C.items():
        if n < j+r:
            continue
        for (p,h), mult in terms.items():
            a = Fraction(comb(n-j,r)*mult,p)
            labeled[p,h] += factorial(n)*a
            unlabeled[p,h] += h*a
    for row in (labeled, unlabeled):
        assert all(t>=0 and t.denominator == 1 for t in row.values())
    assert unlabeled[3**k,3**k] == (comb(n-2*k,k) if n>=3*k else 0)
    return +labeled, +unlabeled


def direct(n):
    """Enumerate all tournaments, relabel each new isomorphism class explicitly."""
    E = list(combinations(range(n),2))
    rank = {e:i for i,e in enumerate(E)}
    relabel = []
    for order in permutations(range(n)):
        base = sum(1<<i for i,(x,y) in enumerate(E) if order[x] > order[y])
        table = [rank[tuple(sorted((order[x],order[y])))] for x,y in E]
        relabel.append((base,table))
    seen = bytearray(1<<len(E))
    found = defaultdict(lambda: (Counter(), Counter()))
    for M in range(len(seen)):
        if seen[M]:
            continue
        orbit = set()
        counts = Counter()
        for base,table in relabel:
            A = base
            for i,bit in enumerate(table):
                A ^= ((M>>bit)&1)<<i
            counts[A.bit_count()] += 1
            orbit.add(A)
        for A in orbit:
            seen[A] = 1
        k = min(counts)
        p,h = counts[k], factorial(n)//len(orbit)
        found[k][0][p,h] += len(orbit)
        found[k][1][p,h] += 1
    return found

def slater(n,k):
    """Printed expressions from Slater (1961), pp. 305-306."""
    if k==1:
        return Fraction(3*n**2-13*n+14,6)
    if k==2:
        return Fraction(9*n**4-78*n**3+235*n**2-438*n+680,72)
    if k==3:
        return Fraction(135*n**6-1755*n**5+8685*n**4-27185*n**3
                        +77820*n**2-157204*n+210336,6480)


if __name__ == "__main__":
    degrees = range(1,5 if "--four" in sys.argv else 4)
    tables = {k:coefficients(k) for k in degrees}
    for n in range(1,8):
        counts = direct(n)
        for k in degrees:
            assert counts[k] == formula(k,tables[k],n)
        print("All labeled tournaments and isomorphism classes agree at order", n, flush=True)
    for k in degrees:
        C = tables[k]
        poly = [[],[]]
        for n in range(2*k,4*k+1):
            a,b = formula(k,C,n)
            if k<=3:
                assert sum(a.values()) == slater(n,k)*factorial(n)
            if k==1:
                assert sum(b.values()) == comb(n-1,2)
            poly[0].append(Fraction(sum(a.values()),factorial(n)))
            poly[1].append(sum(b.values()))
        for col, arr in enumerate(poly):
            terms = []
            for i in range(2*k+1):
                terms.append(arr[0])
                arr = [y-x for x,y in zip(arr,arr[1:])]
            first = Fraction(terms[-1],factorial(2*k))
            second = Fraction(terms[-2],factorial(2*k-1)) - first*sum(range(2*k,4*k))
            assert first == Fraction(1,2**k * factorial(k))
            assert second == first*(Fraction(-13*k,3) if not col else -3*k)
            print("Binomial basis C(n-2k,j) for k =", k, "column", col,
                  "coefficients", [str(x) for x in terms])
    print("All checks passed.")

