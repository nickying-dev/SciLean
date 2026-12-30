from itertools import combinations
from collections import defaultdict
def move(i,j):
    return abs((j//8-i//8)*(j%8-i%8))==2
def edges(i,j):
    return i,j,2*j-i,3*j-2*i
all_lines=[edges(i,j) for i,j in combinations(range(64),2)
    if move(i,j) and 3*(j//8)-2*(i//8)<8 and 0<=3*(j%8)-2*(i%8)<8]
assert len(all_lines)==40
def mask(items):
    return sum(1<<x for x in items)
inside=list(map(lambda L:mask(L[1:-1]),all_lines))
outside=list(map(lambda L:mask((L[0],L[-1])),all_lines))
# once and twice encode vertices of degree at least one and exactly two.
def subsets(k,i=0,once=0,twice=0,P=()):
    if not k:
        yield P
        return
    for j in range(i,41-k):
        A,B=inside[j],outside[j]
        if A&once or (A|B)&twice:continue
        yield from subsets(k-1,j+1,once|A|B,twice|A|(once&B),P+(j,))
D=[tuple((x+8*y if s else 8*x+y) for i in range(64)
    for x,y in [(7-i//8 if u else i//8,7-i%8 if v else i%8)])
    for u in (0,1) for v in (0,1) for s in (0,1)]
def image(P,g):
    return tuple(sorted(tuple(sorted(g[i] for i in all_lines[j])) for j in P))
def canonical(P):
    return min(image(P,g) for g in D)
# For a free end x of a path, M[x] is its other end.
# An isolated vertex points to itself. Internal vertices have value -1.
def connect(M,x,y):
    u,v=M[x],M[y]
    if u<0 or v<0 or u==y:return False
    M[x]=M[y]=-1
    M[u],M[v]=v,u
    return True
def completions(P):
    M=list(range(65))
    E=[]
    for L in P:
        for x,y in zip(L,L[1:]):
            if not connect(M,x,y):return
            E.append((x,y))
    yield from extend(M,65-len(E),E)
adj=[[j for j in range(65) if i!=j and (max(i,j)==64 or move(i,j))] for i in range(65)]
# k counts the path components, including singleton vertices.
def extend(M,k,E):
    if k==1:
        x,y=[i for i,m in enumerate(M) if m>=0]
        if x in adj[y]:yield E+[(x,y)]
        return
    best=65
    for i,m in enumerate(M):
        # With two paths, reserve the very last edge for closure above.
        if m<0 or (k==2 and i==m):continue
        need=1+(i==m)
        nb=[j for j in adj[i] if M[j]>=0 and j!=m]
        slack=len(nb)-need
        if slack<0:return
        if slack<best:
            x,quota,L,best=i,need,nb,slack
            if not best:break
    for choice in combinations(L,quota):
        M2=M.copy()
        if all(connect(M2,x,y) for y in choice):
            yield from extend(M2,k-quota,E+[(x,y) for y in choice])
def paths(E):
    N=[[] for _ in range(65)]
    for x,y in E:
        N[x].append(y)
        N[y].append(x)
    assert all(len(nb)==2 for nb in N)
    p=[64,min(N[64])]
    while True:
        a,b=N[p[-1]]
        z=a if b==p[-2] else b
        if z==64:break
        p.append(z)
    assert sorted(p)==list(range(65))
    return p[1:]
def tour_class(p):
    return min(tuple(g[i] for i in p[::t]) for g in D for t in (-1,1))
def encode(p):
    return ''.join('0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ+-'[i] for i in p)
def count(k):
    by_shape=defaultdict(set)
    sets=cycles=0
    tours=set()
    shapes=set()
    for P in subsets(k):
        sets+=1
        key=canonical(P)
        shapes.add(key)
        for E in completions(tuple(all_lines[j] for j in P)):
            cycles+=1
            path=paths(E)
            assert tuple(path) not in tours
            tours.add(tuple(path))
            by_shape[key].add(tour_class(path))
    print(k,sets,len(shapes),cycles)
    for j,key in enumerate(sorted(by_shape),1):
        for p in sorted(by_shape[key]):print(j,encode(p))
if __name__=='__main__':
    count(11)
    count(10)
