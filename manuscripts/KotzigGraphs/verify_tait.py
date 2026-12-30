"""Independent finite checks for the theorems on Tait colorings.

Python 3, standard library only. Counts all proper edge-colorings
and checks Hamiltonicity directly in their bicolored subgraphs.
The bounds in the article hold for all orders by proof, independently
of this script. Vertices are numbered from zero.
"""
from collections import Counter
from itertools import combinations, permutations, product

def proper(edges):
    n = 1+max(max(e) for e in edges)
    assert sorted(Counter(x for e in edges for x in e).values()) == [3]*n
    assert all(x != y for x,y in edges)
    assert len(set(tuple(sorted(e)) for e in edges)) == len(edges)
    remaining = [7]*n
    colors = [-1]*len(edges)
    def rec(todo):
        if not todo:
            yield tuple(colors)
            return
        i = min(todo, key=lambda j: bin(remaining[edges[j][0]] &
                                       remaining[edges[j][1]]).count('1'))
        a,b = edges[i]
        opts = remaining[a] & remaining[b]
        while opts:
            t = opts & -opts
            remaining[a] ^= t
            remaining[b] ^= t
            colors[i] = t.bit_length()-1
            yield from rec(todo-{i})
            colors[i] = -1
            remaining[a] ^= t
            remaining[b] ^= t
            opts ^= t
    yield from rec(set(range(len(edges))))

def is_perfect(edges,colors):
    n = 1+max(max(e) for e in edges)
    for c in range(3):
        nb = [[] for _ in range(n)]
        for (x,y),z in zip(edges,colors):
            if z!=c:
                nb[x].append(y)
                nb[y].append(x)
        reach = {0}
        todo = [0]
        while todo:
            x = todo.pop()
            for y in nb[x]:
                if y not in reach:
                    reach.add(y)
                    todo.append(y)
        if len(reach)<n:
            return False
    return True

def count(edges):
    c = p = 0
    for colors in proper(edges):
        c += 1
        p += int(is_perfect(edges,colors))
    assert c%6==p%6==0
    return c,p//6

def small(n):
    edges = [(0,1+i) for i in range(3)]
    edges += [(1+i,4+2*i+j) for i in range(3) for j in range(2)]
    if n == 14:
        edges += [(10+i,4+2*j+int(i==j)) for i in range(3) for j in range(3)]
        edges += [(13,5+2*i) for i in range(3)]
    else:
        edges += [(10+j,4+2*i+j) for i in range(3) for j in range(2)]
        edges += [(12+i,4+2*((i+j)%3)+j) for i in range(3) for j in range(2)]
        edges += [(15,12+i) for i in range(3)]
    return edges

def check_small():
    d14 = {}
    d16 = Counter()
    word = lambda s: ''.join(map(str,s))
    for colors in proper(small(14)):
        if colors[:3] != (0,1,2):
            continue
        a = word(colors[3:9:2])
        assert a not in d14
        d14[a] = word(colors[9+3*((i+1)%3)+i] for i in range(3))
    for colors in proper(small(16)):
        if colors[:3] == (0,1,2):
            d16[word(colors[3:9:2])] += 1
    assert set(d14)==set(d16)
    for a in sorted(d14):
        print(a,d14[a],d16[a])
    assert [d14[a] for a in sorted(d14)] == '011 222 012 212 111 120 002 000'.split()
    assert [d16[a] for a in sorted(d16)] == [3,2,3,3,2,2,3,2]
    assert count(small(14))[0]==48 and count(small(16))[0]==120
    print('14 and 16 vertices: all counts agree.')

def theta():
    values = Counter()
    for a,b,c in permutations(range(3)):
        for p,q,r in permutations(range(3)):
            if a == p:
                continue
            for e,f in product(set(range(3))-{b,q},set(range(3))-{c,r}):
                W = [3-a-p,3-b-e,3-e-q,3-c-f,3-f-r]
                values[''.join(x for x,y in zip('xyzuv',W) if W.count(y)==1)] += 1
    assert values == {k:6 for k in ('xy','xz','xu','xv','zu','yv')}
    print('12-vertex pentagon calculation',dict(values))

def ladder(m,t):
    return ([(2*i,2*i+1) for i in range(m)] +
            [(i,i+2) for i in range(2*m-2)] +
            [(2*m-2+i,i^t) for i in range(2)])

def triangle(edges):
    n = 1+max(max(e) for e in edges)
    neighbors = [a+b for a,b in edges if 0 in (a,b)]
    return ([e for e in edges if 0 not in e] +
            list(zip(neighbors,(0,n,n+1))) + [(0,n),(n,n+1),(n+1,0)])

def check_ladders():
    for m in range(2,11):
        c,p = count(ladder(m,1))
        assert c==2**m+(4 if m%2 else 2)
        assert bool(p)==(m%2 or m==2)
        if m>=3:
            c,p = count(ladder(m,0))
            assert c==2**m+(8 if m%2==0 else -2)
            assert bool(p)==(m==3)
        if m>=4 and m%2==0:
            c,p = count(triangle(ladder(m-1,1)))
            assert c==2**(m-1)+4 and p>0
    print('Closed ladders and triangle expansions through 20 vertices agree.')
if __name__=='__main__':
    theta()
    check_small()
    check_ladders()
