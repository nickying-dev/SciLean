"""Finite local checks for SimultaneousMapColorings.tex using Python 3 only."""
from itertools import permutations

def vertex(q,reverse=False):
    odd = sum(q[i]>q[j] for i in range(4) for j in range(i+1,4))%2
    return (-q[3]*(2 if bool(odd)^reverse else 1))%5

triples=0
pairs=0
for a,b,c,d in permutations([1,2,3,4]):
    q=(a,b,c,d)
    edges={(a+b)%5,(b+c)%5,(c+a)%5}
    assert len(edges)==3
    assert set(range(5))-edges=={vertex(q),vertex(q,True)}
    for u,v in [(a,b),(b,c),(c,a)]:
        assert len({2*u%5,2*v%5,(u+v)%5})==3
    for reverse in (False,True):
        assert vertex(q,reverse)==vertex((b,c,a,d),reverse)
        assert vertex(q,reverse) in {2*a%5,2*b%5,2*c%5}
        for neighbor in [(b,a,c,d),(b,a,d,c)]:
            assert vertex(q,reverse)!=vertex(neighbor,reverse)
            pairs+=1
    triples+=1
print(triples,'local permutations checked')
print(pairs,'adjacent endpoint pairs checked with both rules')

# K4 must use 4 different vertex colors, hence the identity assignment suffices.
edges=list((u,v) for u in range(4) for v in range(u+1,4))
def extend(i,colors):
    if i==len(edges):return True
    u,v=edges[i]
    forbidden={u,v}|{colors[j] for j,e in enumerate(edges[:i]) if u in e or v in e}
    return any(extend(i+1,colors+[a]) for a in set(range(4))-forbidden)
assert not extend(0,[])
print('K4 has no total 4-coloring')

