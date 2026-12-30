"""Independent checks of the explicit construction in Wazir.tex.
Only the Python 3 standard library is needed. The proof does not rely on the program.
"""
from itertools import product
from random import Random


def unit_edges(path):
    return {frozenset((x, y)) for x, y in zip(path, path[1:] + path[:1])}


def rectangle(x, y, w, h, from_left, choices):
    """Open a cycle in a w by h rectangle along a boundary vertical edge.
    Return the attachment row and the directed path between the ends of that edge.
    """
    assert w >= 1 and (h == 2 or (h == 3 and w % 2 == 0))
    if h == 2:
        xs = list(range(x, x+w))[::1 if from_left else -1]
        return y, [(i, y) for i in xs] + [(i, y+1) for i in xs[::-1]]
    edges = set()
    for i in range(x, x+w, 2):
        edges |= unit_edges([(i, y), (i+1, y), (i+1, y+1), (i+1, y+2),
                            (i, y+2), (i, y+1)])
        if i > x:
            r = y + next(choices)
            for j in (i-1, i):
                edges.remove(frozenset(((j, r), (j, r+1))))
            for k in (r, r+1):
                edges.add(frozenset(((i-1, k), (i, k))))
    r = y + next(choices)
    j = x if from_left else x+w-1
    first, last = (j, r), (j, r+1)
    edges.remove(frozenset((first, last)))
    path = [first]
    while path[-1] != last:
        edge, = [e for e in edges if path[-1] in e]
        edges.remove(edge)
        path.append(next(iter(edge-{path[-1]})))
    assert not edges and len(path) == 3*w
    return r, path


def insert(path, x, y, sub):
    for i, (a, b) in enumerate(zip(path, path[1:])):
        if a == (x, y) and b == (x, y+1):
            return path[:i+1] + sub + path[i+1:]
        if b == (x, y) and a == (x, y+1):
            return path[:i+1] + sub[::-1] + path[i+1:]
    raise ValueError("missing edge")


def columns(a, b, h):
    return [(a, i) for i in range(1, h+1)] + [(b, i) for i in range(h, 0, -1)]


def span(a, b):
    e = 1 if b > a else -1
    return list(range(a, b+e, e))


def build(m, bits):
    n = 2*m
    if m == 1:
        return [(1, 0), (1, 1), (2, 1), (2, 0)]
    assert m == 3 or m >= 5
    s = m//6
    d, p = 6*s, 2*s
    choices = iter(bits)
    X = [None, m+1]
    for i in range(1, m):
        mid = [m-i, m+i+1]
        X.extend(mid[::-1] if i % 2 else mid)
    X.append(m)
    route = [(X[1], 0)]
    for j in range(1, m+1):
        a, b = X[2*j-1], X[2*j]
        if m == 5 and bits[0] and j in [3, 5]:
            raw = ('81 82 72 73 83 84 94 93 92 91' if j == 3 else
                   '01 02 03 04 05 95 85 75 74 64 65 55 54 53 63 62 52 51')
            P = [(int(x) or 10, int(y)) for x,y in raw.split()]
        elif j == m:
            if m < 6:
                P = [(a, y) for y in range(1, m+1)]
                for i, x in enumerate(range(2*m-1, m, -1)):
                    P.extend((x,y) for y in ((m-1, m) if i % 2 else (m, m-1)))
                P.extend((b,y) for y in range(m, 0, -1))
            else:
                P = [(a, y) for y in range(1,m)]
                P.extend((x,m) for x in span(a,b))
                P.extend((b,y) for y in range(m-1, 0, -1))
                y, R = rectangle(m+1, d-2, p, 3, True, choices)
                P = insert(P, m, y, R)
                for y in range(d+1, m, 2):
                    P = insert(P, m, y, [(m+1, y), (m+1, y+1)])
        elif j % 2 == 0:
            P = columns(a, b, j+1)
            if j > 2:
                y, R = rectangle(a+1, j, j-2, 2, True, choices)
                P = insert(P, a, y, R)
        elif m < 6 or j < d-1:
            P = columns(a, b, j)
            if j > 1:
                y, R = rectangle(m+1, j-1, j-1, 2, False, choices)
                P = insert(P, a, y, R)
        elif j == d-1:
            P = columns(a, b, d)
            y, R = rectangle(m+p+1, d-2, d-p-2, 3, False, choices)
            P = insert(P, a, y, R)
        else:
            P = columns(a, b, j+1)
            y, R = rectangle(m+2, j, j-2, 2, False, choices)
            P = insert(P, a, y, R)
        assert len(P) == 4*j-2
        route.extend(P)
        route.append((b,0))
        if j != m:
            c = X[2*j+1]
            route.extend((b,-y) for y in range(1, j))
            route.extend((x,-j) for x in span(b,c))
            route.extend((c,-y) for y in range(j-1,-1,-1))
    if s:
        assert next(choices, None) is None
    return route


def check(m, bits):
    P = build(m,bits)
    n = 2*m
    assert len(P) == n*n
    assert set(P) == set(product(range(1,n+1),range(1-m,m+1)))
    assert all(abs(a-c)+abs(b-d)==1 for (a,b),(c,d) in zip(P,P[1:]))
    assert [i for i,(_,y) in enumerate(P,1) if y==0] == [j*j for j in range(1,n+1)]
    if n >= 10:
        assert P[:3] == [(m+1,0),(m+1,1),(m+2,1)]
        assert P[-3:] == [(m,2),(m,1),(m,0)]
    return tuple(P)


def covers(m):
    """All path covers of the (m-1) by 2m rectangle in Lemma 2.1.
    For each ordered list of endpoint pairs, return its multiplicity.
    """
    from collections import Counter
    n=2*m
    size=n*(m-1)
    adj = [[j for j in range(size) if abs(j//n-i//n)+abs(j%n-i%n)==1]
           for i in range(size)]
    result=Counter()
    def add(i, occupied, signature):
        if i==m:
            assert len(occupied)==size
            result[signature]+=1
            return
        endpoints=2*(m-i-1)
        def dfs(x, a, remain):
            if x//n > remain:
                return
            if not remain:
                if a<x<n:
                    add(i+1,occupied,signature+((a+1,x+1),))
                return
            if sum(j not in occupied for j in range(n)) <= endpoints:
                return
            for y in adj[x]:
                if y in occupied:
                    continue
                occupied.add(y)
                dfs(y, a, remain-1)
                occupied.remove(y)
        for a in range(n):
            if a not in occupied:
                occupied.add(a)
                dfs(a,a,4*i-1)
                occupied.remove(a)
    add(1,set(),())
    return result


def small():
    for m, expected in [(2,0),(3,1),(4,0)]:
        ways=covers(m)
        count=0
        cols=set(range(1,2*m+1))
        for low, L in ways.items():
            a,b=sorted(cols-set(sum(low,())))
            if b!=a+1:continue
            for high,H in ways.items():
                perm=[a,b]
                for x,y in [s for pair in zip(high,low) for s in pair]:
                    if perm[-1] not in (x,y):break
                    perm.append(x+y-perm[-1])
                if set(perm)==cols:count+=L*H
        assert count==expected
        print("Side",2*m,"rectangle covers",sum(ways.values()),
              "normalised tours",count)

def main():
    small()
    rng = Random(1985)
    count = 0
    for m in [1,3] + list(range(5,65)):
        k = 3*(m//6)-1 if m>=6 else int(m==5)
        if k<=8:
            words = list(product((0,1), repeat=k))
        else:
            words = sorted({tuple(rng.randrange(2) for _ in range(k)) for _ in range(8)})
        assert len({check(m,t) for t in words})==len(words)
        count+=len(words)
    print("Verified",count,"numbered tours up to side 128.")
    P = build(8,[0,0])
    for y in range(1,9):
        print(''.join(str((int((P.index((x,y))+1)**0.5)+1)//2) for x in range(1,17)))


if __name__ == '__main__':
    main()
