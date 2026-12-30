"""Small checks of both constructions in InducedStars.
Python 3.10+.  Requires NumPy for small eigenvalue calculations only.
"""
from collections import Counter
from itertools import combinations, product
from math import floor
import numpy as np


def add(G, u, v):
    assert u != v and v not in G[u]
    G[u].add(v)
    G[v].add(u)


def complete(G, Q):
    for u, v in combinations(Q, 2):
        add(G, u, v)


def regular(alpha, extra):
    a, b = floor(alpha)-1, floor((alpha-1)**2)
    h = a+b
    d = h+extra
    p = d+1-h
    G = []
    groups, missing, stars = [], [], []

    def new(t):
        S = list(range(len(G), len(G)+t))
        G.extend(set() for _ in S)
        return S

    F = {}
    for i, j in product(range(d), range(h)):
        B = new(a+p)
        F[i,j] = B
        for u in B[:a]:
            for v in B[a:]:
                add(G,u,v)
        complete(G,B[a:])
        groups.append(B)
        missing.append(B[:a])
    for i, k in product(range(d),range(a)):
        S = [F[i,j][k] for j in range(h)]
        complete(G,S)
        groups.append(S)
    for j, k in product(range(h),range(a,a+p)):
        R = [new(d) for _ in range(b)]
        for S in R:
            complete(G,S)
            groups.append(S)
        for i in range(d):
            c = F[i,j][k]
            leaves = [S[i] for S in R]
            for v in leaves:
                add(G,c,v)
            stars.append([c]+leaves)
            witness = set(F[i,j][:a]+leaves)
            assert len(witness) == a+b and witness <= G[c]
            assert all(G[u].isdisjoint(witness) for u in witness)
    assert all(len(N)==d for N in G)
    # Independent entrywise check P-A = direct sum of I+J and I-A(star).
    rows = [Counter() for _ in G]
    for S in groups:
        for u in S:
            rows[u].update(S)
    for u in range(len(G)):
        rows[u].subtract(G[u])
        rows[u][u]-=1
    for S in missing:
        for u in S:
            rows[u].subtract(S)
    for c,*Y in stars:
        rows[c].update(Y)
        for y in Y:
            rows[y][c]+=1
    assert all(all(x==0 for x in row.values()) for row in rows)
    if len(G)<400:
        A = np.zeros((len(G),len(G)))
        for u,N in enumerate(G):
            A[u,list(N)]=1
        assert np.linalg.eigvalsh(A)[0]>=-alpha-1e-9
    print("alpha",alpha,"degree",d,"vertices",len(G),"leaves",a+b)


def bipartite(q,m,d):
    t, h = divmod(q,m)
    u = q*h//m
    n = t*q+u
    assert m<=n and n==q*q//m
    S = [list(range(m))+list(range(m+j*q,m+(j+1)*q)) for j in range(t)]
    if h:
        S.append(list(range(h))+list(range(m+t*q,m+n)))
    G = [set() for _ in range(m+n+d*len(S))]
    for x,y in product(range(m),range(m,m+n)):
        add(G,x,y)
    for i,B in enumerate(S):
        Y = range(m+n+i*d,m+n+(i+1)*d)
        complete(G,Y)
        for x,y in product(B,Y):
            add(G,x,y)
    A = np.zeros((len(G),len(G)))
    for x,N in enumerate(G):
        A[x,list(N)]=1
    assert min(map(len,G))>=d
    assert not A[:m,:m].any() and not A[m:m+n,m:m+n].any() and A[:m,m:m+n].all()
    assert np.linalg.eigvalsh(A)[0] >= -q-1e-9


if __name__=="__main__":
    for alpha in (2,2.5,3,3.25,4):
        for extra in (0,1):
            regular(alpha,extra)
    for q in range(1,11):
        for m in range(1,q+1):
            bipartite(q,m,8)
    print("55 complete bipartite instances passed.")

