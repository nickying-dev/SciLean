"""Checks the edge sets directly for Rosa's problem. No external libraries."""
from itertools import combinations

def make(layers, lengths):
    edges = [(0,1)] + [(v,w) for w in (2,3) for v in (0,1,4,5)] + [(0,6),(4,6),(1,7),(5,7)]
    N=8
    for i in range(2):
        old = [4+i,6+i,6+i]
        for j in range(layers[i]):
            new=list(range(N,N+3))
            for k in range(3):
                edges.append((old[k],new[k]))
                if j: edges.append((old[(k+1)%3],new[k]))
            old=new
            N+=3
        N1=N+lengths[i]
        edges.extend((u,v) for u,v in combinations(range(N,N1),2) if v-u<=2)
        for a,(x,y) in zip(old,[(N,N+1),(N1-2,N1-1),(N,N1-1)]):
            edges.extend(((a,x),(a,y)))
        N=N1
    return N,edges

def masks(N,edges):
    A=[0]*N
    for u,v in edges:
        A[u]|=1<<v
        A[v]|=1<<u
    return A

def peel(A,S):
    while True:
        U=S
        for v,M in enumerate(A):
            if (M&S).bit_count()<=2:
                S &= ~(1<<v)
        if U==S: return S


def check(layers, lengths, all_subsets=False):
    N,E=make(layers,lengths)
    S=(1<<N)-1
    A=masks(N,E)
    assert len(E)==2*N-3
    assert sorted(v.bit_count() for v in A)==[3]*6+[4]*(N-6)

    if all_subsets:
        # Traverse every vertex subset by changing one vertex each time.
        U=0
        count=0
        for j in range(1,1<<N):
            bit=j&-j
            degree=(A[bit.bit_length()-1]&U).bit_count()
            count+=-degree if bit&U else degree
            U^=bit
            if U&(U-1):
                assert count<=2*U.bit_count()-3
        print("Laman inequality holds for every subset at order",N)

    incident=[{k for k,e in enumerate(E) if v in e} for v in range(N)]
    claimed=set()
    for s,t in itertools.permutations(range(4),2):
        if not A[s]>>t&1:
            continue
        for i,j in combinations(incident[s],2):
            for k in incident[t]-incident[s]:
                claimed.add(frozenset((i,j,k)))
    actual=set()
    for r in range(4):
        for subset in combinations(range(len(E)),r):
            H=A[:]
            for k in subset:
                x,y=E[k]
                H[x]^=1<<y
                H[y]^=1<<x
            if peel(H,S)==0:
                assert r==3
                actual.add(frozenset(subset))
    assert actual==claimed
    for solution in actual:
        for k in solution:
            assert all(A[v].bit_count()==4 for v in E[k])
    print('layers',layers,'lengths',lengths,'vertices',N,'edges',len(E),'optimal sets',len(actual))

if __name__=="__main__":
    import itertools
    check((2,2),(3,3),True)
    check((2,2),(3,5))
    check((2,3),(3,3))
    check((3,3),(3,3))
    check((3,4),(5,7))

