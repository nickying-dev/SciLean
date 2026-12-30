"""Independent finite checks for NonforcingPairs.tex. Standard Python only."""
from itertools import product, permutations, combinations
def require(ok):
    if not ok:
        raise AssertionError()

def addable(V,P):
    return {(x,y) for x,y in permutations(V,2)
            if (x,y) not in P and (y,x) not in P
            and all(((a,x) not in P or (a,y) in P) and
                    ((y,a) not in P or (x,a) in P) for a in V)}

def close(V,R):
    R=set(R)
    for x in V:
        for y in V:
            if (y,x) in R:
                for z in V:
                    if (x,z) in R:R.add((y,z))
    return R

def valid(V,P):
    return not any(a==b for a,b in P) and close(V,P)==P

def subsets(arcs):
    for size in range(len(arcs)+1):
        for sub in combinations(arcs,size):yield frozenset(sub)

def path_criterion(V,D):
    def clean(B,J):
        M=close(V,B)
        return not (M&J) and all(x!=y for x,y in M)
    unmarked=set(permutations(V,2))-D
    out=set()
    for P in subsets(unmarked):
        if not clean(P,D):continue
        if any(clean(P|{e},D) for e in unmarked-P):continue
        if all(clean(P|{d},D-{d}) for d in D):
            out.add(P)
    return out

def conflicts(V,D,R):
    # Strict P, plus its ordinary reflexive closure W.
    P=R-D
    W=P|{(i,i) for i in V}
    if not valid(V,P):return None
    if not D<=addable(V,P):return None
    B=[(i,j) for i,j in permutations(V,2) if (i,j) not in R and (j,i) not in P
       and not any((a,i) in W and (j,b) in W for a,b in D)]
    H=[{j for j,(c,d) in enumerate(B) if i!=j and
       (a==d or c==b or (a,d) in R or (c,b) in R)}
       for i,(a,b) in enumerate(B)]
    return B,H

def colouring(H):
    V=sorted(range(len(H)),key=lambda i:-len(H[i]))
    if not H:return []
    def trycol(j,t,used):
        if j==len(H):return True
        x=V[j]
        for a in range(min(t,used+1)):
            if all(col[y]!=a for y in H[x]):
                col[x]=a
                if trycol(j+1,t,max(used,a+1)):return True
                col[x]=-1
        return False
    for t in range(1,len(H)+1):
        col=[-1]*len(H)
        if trycol(0,t,0):return col
    raise AssertionError()

def extend(X,D,R,B,col):
    Z=set(X)
    Q=set(R-D)
    n=len(Z)
    t=max(col,default=-1)+1
    S=[{z for z in X if any(a==i and (z==y or (z,y) in R)
                             for a,(x,y) in zip(col,B))}
       for i in range(t)]
    T=[Z-s for s in S]
    P=Q.copy()
    arcs=set()
    for i in range(t):
        a=n+2*i;b=a+1
        arcs.add((a,b))
        P.update((a,n+2*j+1) for j in range(t) if i!=j)
        P.update((x,b) for x in S[i])
        P.update((a,x) for x in T[i])
        P.update((x,a) for x in X if all(x in U for U in S)
                 and all((x,z) in Q for z in T[i]))
        P.update((b,x) for x in X if all(x in U for U in T)
                 and all((z,x) in Q for z in S[i]))
    V=range(n+2*t)
    require(valid(V,P))
    require(addable(V,P)==D|arcs)
    return t

def realised(X):
    out={}
    for options in product(range(3),repeat=len(X)*(len(X)-1)//2):
        P=frozenset((x,y) if a==1 else (y,x)
                    for (x,y),a in zip(combinations(X,2),options) if a)
        if valid(X,P):
            D=frozenset(addable(X,P))
            out.setdefault(D,set()).add(P)
    return out

def broken(V,D):
    # Check all tie orders independently.
    for order in permutations(V):
        yield frozenset((x,y) for x,y in D if (y,x) not in D or order.index(x)<order.index(y))

def lifted(V,D):
    for A in subsets(D):
        F=D|{(y,x) for x,y in A}
        if all(((x,z) in F)==((y,z) in F) and ((z,x) in F)==((z,y) in F)
               for x,y in A for z in V if z!=x and z!=y):yield F

def test(n):
    V=range(n); universe=set(permutations(V,2))
    # Generate all transitive preorders, diagonal omitted.
    allR=[R for R in subsets(universe) if close(V,R)&universe==R]
    direct=realised(V)
    acyclic=set(D for F in direct for D in broken(V,F))
    values={}
    count=0
    for D in subsets(universe):
        if n<=3:require(path_criterion(V,D)==direct.get(D,set()))
        best=n+1
        for R in allR:
            if not D<=R:continue
            C=conflicts(V,D,R)
            if C is None:continue
            B,H=C
            col=colouring(H)
            t=extend(V,D,R,B,col)
            require(t<=n)
            best=min(best,t)
            count+=1
        values[D]=best
        require((best==0)==(D in direct))
        minimum=close(V,D)&universe
        require((best<=n)==(conflicts(V,D,minimum) is not None))
    for D,v in values.items():
        if any(a==b for a,b in close(V,D)):continue
        star=min(values[F] for F in lifted(V,D))
        require((star==0)==(D in acyclic))
        require((star<=n)==(v<=n))
    print(n,len(values),"digraphs,",len(direct),"realizable,",count,"admissible completions checked")

def sharp(n):
    X=range(n)
    sizes=[3]*(n%2)+[2]*((n-3*(n%2))//2)
    rank=[i for i,s in enumerate(sizes) for _ in range(s)]
    D=frozenset((i,j) for i,j in permutations(X,2) if rank[i]<rank[j])
    B,H=conflicts(X,D,D)
    C=[]
    for l,s in enumerate(sizes):
        A=[x for x in X if rank[x]==l]
        C.extend(B.index((u,v)) for u,v in zip(A,A[1:]+A[:1]))
    require(len(C)==n and all(j in H[i] for i,j in combinations(C,2)))
    require(extend(X,D,D,B,[y for x,y in B])==n)

if __name__=='__main__':
    for n in range(1,5):test(n)
    for n in range(4,21):sharp(n)
    print("The sharp examples and constructions passed for 4<=n<=20.")

