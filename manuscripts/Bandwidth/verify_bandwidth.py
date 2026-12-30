"""Small independent exact checks for Bandwidth.tex. Standard Python 3.
The proofs do not use these computations.
"""
from fractions import Fraction
from itertools import combinations
from math import comb

def constant(k):
    return min((Fraction(comb(d,2) + comb(k+1-d,2), d), d)
               for d in range(1,k+1))


def clique(rows,subset,q):
    # Rows record the lower triangle of the adjacency matrix.
    if q==1:
        return bool(subset)
    while subset.bit_count()>=q:
        i=subset.bit_length()-1
        subset ^= 1<<i
        if clique(rows,subset&rows[i],q-1):
            return True
    return False

def check_partition(rows,r):
    # Directly test every tail inequality by enumerating vertex deletions.
    H = [0]*r
    for i,row in enumerate(rows):
        e=i-row.bit_count()
        assert e>=H[-1]
        first=next(j for j in range(r) if H[j]<=e)
        H[first]+=1
        assert H==sorted(H, reverse=True)
        for ell in range(1,r+1):
            cut=sum(H[ell-1:])
            # Every set of fewer than 'cut' deletions leaves an ell-clique.
            assert all(clique(rows,(1<<(i+1))-1-setdel,ell)
                       for setdel in range(1<<(i+1)) if setdel.bit_count()<cut)

def test_partitions(n):
    for r in range(1,n+1):
        count=0
        for x in range(1<<comb(n,2)):
            rows=tuple((x>>comb(i,2))&((1<<i)-1) for i in range(n))
            if not clique(rows,(1<<n)-1,r+1):
                count+=1
                check_partition(rows,r)
        print('Column inequalities checked on',count,'ordered graphs for n=',n,'r=',r)

def path_numbers(k,nmax,q=2):
    # Keep all K_(q+1)-free graphs induced by the final k positions.
    scores = {():0}
    transitions={}
    for n in range(1,nmax+1):
        updated = {}
        for rows,score in scores.items():
            if rows not in transitions:
                successors={}
                m=len(rows)
                for incoming in range(1<<m):
                    if clique(rows,incoming,q):
                        continue
                    state = rows+(incoming,)
                    if m==k:
                        state = tuple(row>>1 for row in state[1:])
                    successors[state]=max(successors.get(state,-1),incoming.bit_count())
                transitions[rows]=successors
            for state,delta in transitions[rows].items():
                updated[state] = max(updated.get(state,-1),score+delta)
        scores = updated
        yield max(scores.values())


def check_local(k,n,t):
    m=k+1
    # Maximise over every balanced-end complete multipartite construction,
    # independently of the prescribed choice of q in the manuscript.
    u = max(comb(n,2)-q*comb(k,2)-comb(r//2,2)-comb((r+1)//2,2)
            for q in range(n//k+1) for r in (n-q*k,))
    A = t+comb(n-k,2)
    assert A>=u
    assert (A==u)==(m<=4 or n==m or (n,m)==(8,5)), (n,m,A,u)
    return A-u

def check_constructions(k,n):
    q=(2*n-k)//(2*k)
    r=n-q*k
    def D(s):
        return comb(s//2,2)+comb((s+1)//2,2)
    target=q*comb(k,2)+D(r)
    if q==0:
        assert target==D(n)
        return
    s=r//2
    if s<=k-3:
        blocks=[s+1,k-1]+[k]*(q-1)+[r-s]
    else:
        a=3 if (k,r)==(4,4) else 2
        t=r-k+a
        blocks=[t//2]+[k-1]*a+[k]*(q+1-a)+[(t+1)//2]
    assert sum(blocks)==n and min(blocks)>=1
    color=[i%2 for i,b in enumerate(blocks) for _ in range(b)]
    cost=sum(color[i]==color[j] for i in range(n)
             for j in range(i+1,min(i+k+1,n)))
    assert cost<target, (k,n,cost,target)

def check_colours(k,q):
    r=q-1
    def T(d):
        a,z=divmod(d,r)
        return r*comb(a,2)+z*a
    c,d=min((Fraction(T(d)+r*comb(k-d+1,2),d),d) for d in range(1,k+1))
    if r>=k:
        assert c==0
        return
    p=k-d
    rho=max(Fraction(p),Fraction((d-1)//r-c,r))
    u=c+r*rho
    assert p<=rho<=p+1 and (d-1)//r<=u<=d//r
    b=-(-u.numerator//u.denominator)
    for h in range(b):
        F=sum(min(u-h,u-a) for a in range(b))
        assert F<=rho*(k-h)
    blocks=[(d+i)//r for i in range(r)]
    assert min(blocks)>=max(p,1)
    word=[i%q for i,z in enumerate(blocks*q) for _ in range(z)]
    n=len(word)
    assert n==q*d
    bad=sum(word[i]==word[(i+j)%n] for i in range(n) for j in range(1,k+1))
    assert bad==n*c
    if k<=7 and q<=5:
        # Exact independent dynamic program for finite words on q symbols.
        # Keep a suffix of length at most k, identified under permutations.
        best={():0}
        for m in range(1,4*k+1):
            out={}
            for suffix,cost in best.items():
                for x in range(min(q,len(set(suffix))+1)):
                    nxt=(suffix+(x,))[-k:]
                    ren={}
                    nxt=tuple(ren.setdefault(a,len(ren)) for a in nxt)
                    out[nxt]=min(out.get(nxt,10**9),cost+suffix.count(x))
            best=out
            total=m*k-comb(k+1,2) if m>=k else comb(m,2)
            assert (k-c)*m-comb(k+1,2)<=total-min(best.values())<=(k-c)*m



def check_weights(k,r,d,c,rho):
    p=k-d
    u=c+r*rho
    b=-(-u.numerator//u.denominator)
    assert rho>0 and p<=rho<=p+1
    assert (d-1)//r<=u<=d//r and p<b
    F=[sum(min(u-a,u-j) for j in range(b)) for a in range(b)]+[0]
    assert F[p]==rho*d
    assert all(F[a]==rho*d+comb(p+1,2)-comb(a+1,2)
               and F[a]<=rho*(k-a) for a in range(b))
    intervals=[(F[j+1]/rho,F[j]/rho,rho/(j+1),j) for j in range(p,b)]
    W={}
    for ell in range(1,k+1):
        for a in range(ell):
            s=ell-a
            if s>d:
                assert a<p
                value=Fraction(1)
            else:
                value=sum((max(0,min(s,R)-max(s-1,L))*v
                           for L,R,v,j in intervals if a<=j),Fraction())
            assert 0<=value<=1
            W[ell,a]=value
            if a:
                assert W[ell,a]<=W[ell,a-1] and W[ell,a]<=W[ell-1,a-1]
    for h in range(k+1):
        assert sum(W[s+h,h] for s in range(1,k-h+1))==max(0,u-h)
    # For all subsets of the possible positions in one column, compute
    # the largest sum of the W(ell_t,t) without invoking the integral lemma.
    best=[Fraction(0)]
    # For all subsets of the k earlier positions, compute the least weight
    # of incoming edges, by number of non-neighbours encountered so far.
    least=[Fraction(0)]
    for ell in range(1,k+1):
        best=[best[0]]+[max(best[t] if t<ell else -1,
                            best[t-1]+W[ell,t-1]) for t in range(1,ell+1)]
        least=[min(least[h-1] if h else k+1,
                   least[h]+W[ell,h] if h<ell else k+1) for h in range(ell+1)]
    assert max(best)<=rho
    assert all(least[h]>=max(0,u-h) for h in range(k+1))

def check_all_weights(limit):
    count=0
    for k in range(2,limit+1):
        for r in range(1,k):
            vals=[Fraction(sum(i//r for i in range(d))+r*comb(k-d+1,2),d)
                  for d in range(1,k+1)]
            c=min(vals)
            for d,v in enumerate(vals,1):
                if c!=v:
                    continue
                lo=max(Fraction(k-d),((d-1)//r-c)/r)
                hi=min(Fraction(k-d+1),(d//r-c)/r)
                assert lo<=hi
                for rho in set([lo,hi,(lo+hi)/2]):
                    count+=1
                    check_weights(k,r,d,c,rho)
    print('All',count,'rational weight systems checked through k=',limit)


if __name__=='__main__':
    test_partitions(6)
    check_all_weights(32)
    for k in range(1,7):
        for q in range(2, max(3,k+1) if k<6 else 3):
            r=q-1
            c=min(Fraction(sum(i//r for i in range(d))+r*comb(k-d+1,2),d)
                  for d in range(1,k+1))
            nmax=22 if k<=5 else 10
            gaps=[]
            for n,t in enumerate(path_numbers(k,nmax,q),1):
                assert (k-c)*n-comb(k+1,2)<=t<=(k-c)*n
                if n>k and q==2:
                    gaps.append(check_local(k,n,t))
            print('Finite path optima checked, k=',k,'q=',q,'n<=',nmax)
            if gaps:
                print('m',k+1,'A-u, starting at n=m',gaps)
    for k in range(4,41):
        for n in range(k+2,8*k+1):
            if (n,k)!=(8,4):
                check_constructions(k,n)
    print("All local constructions with 4<=k<=40 and k+2<=n<=8k passed.")
    for k in range(1,101):
        for q in range(2,16 if k<=70 else 3):
            check_colours(k,q)
    print("All multipartite dual and periodic checks passed, k=1..70, q=2..15.")
    print("Binary periodic checks passed up to k=100.")
    print("Finite optima on words checked for 2<=q<=min(k,5), k<=7 and n<=4k.")

