"""Series-parallel networks with ordered poles, by edges and internal vertices.

Polynomials in y are Counters keyed by exponent. The independent check
uses reduced trees and substitutes each edge explicitly. Standard library.
"""
from collections import Counter, defaultdict
from functools import lru_cache
from itertools import product
from math import gcd

def divisors(n):
    return [i for i in range(1,n+1) if n%i==0]

@lru_cache(None)
def mu(n):
    return 1 if n==1 else -sum(mu(d) for d in divisors(n) if d<n)

def add(V,U,factor=1,stretch=1,shift=0):
    for a,c in U.items():
        V[a*stretch+shift]+=factor*c

def mul(V,U,W,factor=1,stretch=1):
    for a,c in U.items():
        if c:
            add(V,W,c*factor,stretch,a)

def formulas(N):
    one = Counter({0:1})
    A = {0:one,1:one}
    P = {1:one}
    S = {1:one}
    B = {1:{(1,0):one}}
    I = {}
    total={1:one}
    for m in range(2,N+1):
        S[m] = Counter()
        for i in range(1,m):
            mul(S[m],P[i],A[m-i],stretch=1)
        S[m]=Counter({x+1:c for x,c in S[m].items()})
        W = Counter()
        for j in range(1,m+1):
            for d in divisors(j):
                mul(W,A[m-j],S[j//d],factor=j//d,stretch=d)
        assert all(c%m==0 for c in W.values())
        A[m]=Counter({x:c//m for x,c in W.items()})
        P[m]=A[m]-S[m]
        data=defaultdict(Counter)
        data[m,0][0]=1
        for r in range(m):
            for g in divisors(m-r):
                H=Counter()
                for d in divisors((m-r)//g):
                    v=(m-r)//(g*d)
                    add(H,A[v],mu(d))
                    add(H,A[v-1],-mu(d))
                assert all(c>=0 for c in H.values())
                if +H:
                    add(data[gcd(g,r),g],+H)
        assert sum(data.values(),Counter())==A[m]
        B[m]=dict(data)
        J=defaultdict(Counter)
        for (d,g),counts in B[m].items():
            if d==1:
                add(J[g],counts)
        for d in divisors(m)[1:]:
            add(J[1],A[m//d],factor=mu(d),shift=m-m//d)
        for a in divisors(m)[1:-1]:
            b=m//a
            for (d,g),counts in B[a].items():
                for h,irr in I[b].items():
                    if gcd(d,h)==1:
                        mul(J[gcd(g,h)],counts,irr,factor=-1,stretch=a)
        assert all(c>=0 for W in J.values() for c in W.values())
        I[m]={g:+W for g,W in J.items() if +W}
        total[m]=sum(I[m].values(),Counter())
        if len(divisors(m))==2:
            total[m].update([0,m-1])
    return A,total

def simple_formulas(N,A):
    one=Counter({0:1})
    R={0:one,1:Counter()}
    S={1:Counter()}
    P={1:one}
    F={(1,0):Counter(),(1,1):one}
    J={}
    for m in range(2,N+1):
        W=Counter()
        for i in range(1,m):
            mul(W,P[i],F[m-i,0]+F[m-i,1],stretch=1)
        S[m]=Counter({x+1:c for x,c in W.items()})
        W=Counter()
        for j in range(1,m+1):
            for d in divisors(j):
                mul(W,R[m-j],S[j//d],factor=j//d,stretch=d)
        assert all(c%m==0 for c in W.values())
        R[m]=Counter({x:c//m for x,c in W.items()})
        F[m,0], F[m,1]=R[m], R[m-1]
        P[m]=F[m,0]+F[m,1]-S[m]
        J[m,0],J[m,1]=F[m,0].copy(),F[m,1].copy()
        for d in divisors(m)[1:]:
            add(J[m,0],A[m//d],factor=mu(d),shift=m-m//d)
        for a in divisors(m)[1:-1]:
            b=m//a
            mul(J[m,0],A[a],J[b,0],factor=-1,stretch=a)
            for i in (0,1):
                mul(J[m,i],F[a,i],J[b,1],factor=-1,stretch=a)
        assert all(c>=0 for i in (0,1) for c in J[m,i].values())
    return F,J

# Direct construction. 0 denotes one edge. S children are ordered,
# and P children are sorted to represent an unordered multiset.
E = (0,())

def combine(t,children):
    L=[]
    for x in children:
        if x[0]==t:
            L.extend(x[1])
        else:
            L.append(x)
    return (t,tuple(L if t==1 else sorted(L)))

@lru_cache(None)
def internal(T):
    if T==E:
        return 0
    t,C=T
    return (len(C)-1 if t==1 else 0)+sum(map(internal,C))

def compose(A,B):
    if A==E:
        return B
    return combine(A[0],(compose(C,B) for C in A[1]))

def mixed(T):
    return T!=E and any(x!=E for x in T[1])

@lru_cache(None)
def direct(T):
    return 1 if T==E else (0 if T[0]==1 else T[1].count(E))

@lru_cache(None)
def simple(T):
    return direct(T)<=1 and all(map(simple,T[1]))

def explicit(N,A,I,F,J):
    alltrees={1:{E}}
    primes={1:set()}
    for m in range(2,N+1):
        G={combine(t,(x,y)) for a in range(1,m)
           for x,y in product(alltrees[a],alltrees[m-a]) for t in (1,2)}
        alltrees[m]=G
        assert Counter(map(internal,G))==A[m]
        composite=set()
        mixed_right=set()
        series_right=set()
        for b in divisors(m)[1:-1]:
            products=set()
            for C,D in product(alltrees[m//b],alltrees[b]):
                T=compose(C,D)
                assert T in G and T not in products
                products.add(T)
                if D in primes[b]:
                    if mixed(D):
                        assert T not in mixed_right
                        mixed_right.add(T)
                    elif D[0]==1:
                        series_right.add(T)
            composite.update(products)
        assert mixed_right.isdisjoint(series_right)
        primes[m]=G-composite
        assert Counter(map(internal,primes[m]))==I[m]
        for i in (0,1):
            assert Counter(internal(T) for T in G if simple(T) and direct(T)==i)==F[m,i]
            assert Counter(internal(T) for T in primes[m] if mixed(T) and simple(T) and direct(T)==i)==J[m,i]
        print('Exact agreement at',m,'edges. All:',len(G),'indecomposable:',len(primes[m]))

if __name__=='__main__':
    A,I=formulas(30)
    for p in range(2,31):
        for q in range(p,30//p+1):
            if len(divisors(p))==len(divisors(q))==2:
                F=A[p*q].copy()
                mul(F,A[p],A[q],factor=-1,stretch=p)
                if p!=q:
                    mul(F,A[q],A[p],factor=-1,stretch=q)
                    add(F,A[q//p],stretch=p)
                    F[p*q-1]+=1
                assert F==I[p*q]
    print('Semiprime formulas agree through 30 edges.')
    F,J=simple_formulas(30,A)
    explicit(10,A,I,F,J)
    for n in range(3,9):
        total=sum(J[m,i][n-2] for i in (0,1) for m in range(n-1,n*(n-1)//2+1))
        print('Simple indecomposable with',n,'vertices:',total+(len(divisors(n-1))==2))
    print('Polynomials by number of internal vertices:')
    for m in range(2,13):
        print(m,sum(I[m].values()),[I[m][i] for i in range(m)])
    print('All and indecomposable at 30 edges:',sum(A[30].values()),sum(I[30].values()))
