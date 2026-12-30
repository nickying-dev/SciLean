"""Independent checks of edge reductions in strongly Hamiltonian cubic graphs.

All unordered perfect matching triples are counted directly. Parallel
edges are distinguished by their positions. The proof uses no search.
"""
from itertools import combinations
from collections import Counter

def heawood():
    edges = [(i,7+j) for i in range(7) for j in range(7)
             if (i-j)%7 in (1,2,4)]
    return edges

def dodecahedron():
    # Dual of the given triangulation. Build it by intersecting faces.
    faces = []
    for i in range(5):
        a, b = 2+i, 7+i
        aa, bb = 2+(i+1)%5, 7+(i+1)%5
        faces += [set(f) for f in [(0,a,aa),(1,b,bb),(a,aa,b),(aa,b,bb)]]
    colours = (0,1,1,2,1,2,3,3,0,3,0,2)
    matchings = [[] for _ in range(4)]
    edges = []
    for i,j in combinations(range(len(faces)),2):
        common = faces[i] & faces[j]
        if len(common) == 2:
            x,y = common
            colour = colours[x] ^ colours[y]
            assert colour
            matchings[colour].append(len(edges))
            edges.append((i,j))
    for x,y in combinations(matchings[1:],2):
        assert cycle(edges,x+y)
    return edges

def vertices(edges):
    return {v for edge in edges for v in edge}

def mate(edges,v):
    return [x if y == v else y for x,y in edges if x == v or y == v]

def reduced(edges,i):
    x,y = edges[i]
    g = [e for e in edges if not (set(e) & {x,y})]
    for v in (x,y):
        g += [tuple(u for u in mate(edges,v) if u != x and u != y)]
    return g

def perfect_matchings(edges,left,chosen=()):
    if not left:
        yield frozenset(chosen)
        return
    v = min(left)
    for i,e in enumerate(edges):
        if v in e and set(e) <= left:
            yield from perfect_matchings(edges,left-set(e),chosen+(i,))

def cycle(edges,subset):
    g = [edges[i] for i in subset]
    if len(g) != len(vertices(edges)):
        return False
    U = {g[0][0]}
    while True:
        V = U | {x for e in g if U & set(e) for x in e}
        if V == U:
            return U == vertices(edges)
        U = V

def count(edges):
    assert all(x != y for x,y in edges)
    deg = Counter(z for e in edges for z in e)
    assert set(deg.values()) == {3}
    E = set(range(len(edges)))
    Ms = list(perfect_matchings(edges,vertices(edges)))
    good = {m for m in Ms if cycle(edges,E-m)}
    n = sum(1 for x,y in combinations(good,2)
            if x.isdisjoint(y) and frozenset(E-x-y) in good)
    assert n%3 == 0
    return n//3

def stats(edges):
    n = count(edges)
    r = [count(reduced(edges,i)) for i in range(len(edges))]
    return n, r

def extremal(m):
    p=m if m%2 or m==2 else m-1
    e=[(x,(x+1)%(2*p)) for x in range(2*p)] + [(x,x+p) for x in range(p)]
    if p<m:
        ring=[0,2*p,2*p+1]
        e=([uv for uv in e if 0 not in uv] + list(zip(mate(e,0),ring))
           + list(combinations(ring,2)))
    return e

def check_extremal():
    for m in range(2,11):
        e=extremal(m)
        n,r=stats(e)
        c=sum(bool(v) for v in r)
        assert n>0 and c==({2:6,3:9,4:9}.get(m,2*m-(m%2==0)))
        if m>=5 and m%2:
            assert all(r[:2*m]) and not any(r[2*m:])
        print(f'Extremal graph on {2*m} vertices has {c} reducible edges.')

if __name__ == '__main__':
    check_extremal()
    for g in (heawood(),dodecahedron()):
        n,r = stats(g)
        print(len(vertices(g)), 'vertices,', n, 'perfect one-factorizations.')
        print('Counts after the',len(r),'reductions:',r)
        assert n > 0 and not any(r)
    for n in range(182,10000,2):
        s = (n-38)//2
        i = s%9
        j = (s-10*i)//9
        assert j>=0 and n == 38+20*i+18*j
    for n in range(62,10000,4):
        s = (n-14)//4
        i = s%3
        j = (s-7*i)//3
        assert j>=0 and n == 14+28*i+12*j
    print('Order formulas checked below 10000.')
