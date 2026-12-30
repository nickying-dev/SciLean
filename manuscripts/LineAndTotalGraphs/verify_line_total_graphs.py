"""Independent small-order comparison for LineAndTotalGraphs.tex (Python 3.10+)."""
from collections import Counter
from fractions import Fraction
from functools import cache
from itertools import combinations, permutations, product
from math import comb, factorial, gcd, prod

# A tuple of sorted (cycle length, degree) pairs includes repeated pairs.
def profiles(N):
    possible = sorted((a,d) for a in range(1,N+1)
                      for d in range(1,N//a+1))
    def extend(start, room, items):
        if room % 2 == 0:
            yield items
        for i in range(start, len(possible)):
            a, d = possible[i]
            if a*d <= room:
                yield from extend(i,room-a*d,items+((a,d),))
    yield from extend(0,N,())

@cache
def fixed(state):
    if not state:
        return 1
    a, d = state[-1]
    counts = Counter()
    for k in range((a-1)//2+1):
        for r in range(1+int(a%2 == 0)):
            if 2*k+r <= d:
                counts[2*k+r,()] += comb((a-1)//2,k)
    for b, e in state[:-1]:
        g = gcd(a,b)
        after = Counter()
        for (t,residual), value in counts.items():
            for k in range(g+1):
                s, f = t+k*b//g, e-k*a//g
                if s>d or f<0:
                    continue
                new = tuple(sorted(residual+((b,f),))) if f else residual
                after[s,new] += value*comb(g,k)
        counts = after
    return sum(v*fixed(R) for (t,R),v in counts.items() if t == d)

def orbit_count(N):
    line, total, residues = Counter(), Counter(), Counter()
    for P in profiles(2*N):
        c = fixed(P)
        if not c:
            continue
        p = sum(a for a,d in P)
        q = sum(a*d for a,d in P)//2
        w = sum(a*comb(d,2) for a,d in P)
        denom = prod(a**r * factorial(r) for (a,d),r in Counter(P).items())
        residues[p,q,w] += Fraction(c,denom)
    for (p,q,w),v in residues.items():
        assert v.denominator == 1
        line[q,w] += v.numerator
        if q+3<=N:
            line[q+3,w+3] -= v.numerator
        for n in range(p+q,N+1):
            total[n,w+3*q] += v.numerator
    assert all(v>=0 for v in line.values())
    return +line,+total

# Generate connected graphs one edge at a time and test isomorphism directly.
def canonical(n, edges):
    deg = [0]*n
    for u,v in edges:
        deg[u]+=1
        deg[v]+=1
    blocks = [[u for u in range(n) if deg[u]==d] for d in sorted(set(deg))]
    best = None
    for perm in product(*(permutations(b) for b in blocks)):
        order = [u for b in perm for u in b]
        f = {u:i for i,u in enumerate(order)}
        key = tuple(sorted(tuple(sorted((f[u],f[v]))) for u,v in edges))
        if best is None or key<best:
            best = key
    return n,best

def connected_types(N):
    line, total = set(), {(1,())}
    roots = {(1,())}
    for q in range(1,N+1):
        after = set()
        for n,edges in roots:
            for u,v in combinations(range(n+1),2):
                if (u,v) not in edges:
                    after.add(canonical(n+int(v==n),edges+((u,v),)))
        roots = after
        for n,edges in roots:
            L = tuple((i,j) for i,j in combinations(range(q),2)
                      if set(edges[i]).intersection(edges[j]))
            line.add(canonical(q,L))
            if n+q<=N:
                T = (edges + tuple((v,n+i) for i,e in enumerate(edges) for v in e)
                     + tuple((n+i,n+j) for i,j in L))
                total.add(canonical(n+q,T))
    return line,total

def multisets(N, types):
    result = Counter({(0,0):1})
    for n,edges in types:
        m = len(edges)
        for k in range(n,N+1):
            for (p,q),number in list(result.items()):
                if p+n==k:
                    result[k,q+m] += number
    return result

if __name__=='__main__':
    N = 6
    data = orbit_count(N)
    connected = connected_types(N)
    for name,values,types in zip(('line','total'),data,connected):
        direct = multisets(N,types)
        assert direct == values, (direct-values,values-direct)
        print(name,'connected totals',[sum(n==k for n,e in types) for k in range(1,N+1)])
        for k in range(N+1):
            row = [values[k,j] for j in range(comb(k,2)+1)]
            print(k,sum(row),row)
    print('All coefficients agree.')

