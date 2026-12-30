"""Exact checks for the enumeration formulas, Python standard library only.

The intersection product and the independent graph enumeration are
implemented separately.  The latter computes isomorphism classes by
taking permutation orbits of edge sets.  No graph library is needed.
"""
from collections import Counter, defaultdict
from itertools import combinations, permutations, product
from math import factorial

def partitions(n,k):
    def grow(a,m):
        if len(a)==n:
            yield a,m+1
            return
        for i in range(min(k,m+2)):
            yield from grow(a+(i,),max(i,m))
    yield from grow((0,),0)

def pair_permutations(n):
    pairs = list(combinations(range(n),2))
    pos = {e:i for i,e in enumerate(pairs)}
    return [tuple(pos[tuple(sorted((p[i],p[j])))] for i,j in pairs)
            for p in permutations(range(n))]

def pair_orbits(p):
    U = set(range(len(p)))
    ans = []
    while U:
        a = min(U)
        orb = 0
        while a in U:
            U.remove(a)
            orb |= 1<<a
            a = p[a]
        ans.append(orb)
    return tuple(sorted(ans))

def orbit_weights(n):
    return Counter(pair_orbits(p) for p in pair_permutations(n))

def pair_mask(n,a):
    return sum(1<<t for t,(x,y) in enumerate(combinations(range(n),2)) if a[x]!=a[y])

def exact_distribution(n,k):
    full = (1<<(n*(n-1)//2))-1
    z = (0,)*k
    d = {full:Counter({z:1})}
    for a,j in partitions(n,k):
        h = pair_mask(n,a)
        new = defaultdict(Counter)
        for f,c in d.items():
            r,s = new[f],new[f&h]
            for b,t in c.items():
                if not t:
                    continue
                r[b] += t
                s[b] -= t
                bb = b[:j-1]+(b[j-1]+1,)+b[j:]
                s[bb] += t
        d = {f:c for f,c in new.items() if any(c.values())}
    patterns = orbit_weights(n)
    out = Counter()
    for f,c in d.items():
        edgepoly = Counter()
        for pattern,mult in patterns.items():
            h = Counter({0:mult})
            for b in pattern:
                if (b&f)==b:
                    s = b.bit_count()
                    h.update({i+s:t for i,t in h.items()})
            edgepoly.update(h)
        for i,u in edgepoly.items():
            for b,t in c.items():
                out[i,b] += u*t
    assert all(t%factorial(n)==0 for t in out.values())
    return {p:t//factorial(n) for p,t in out.items() if t},len(d)-int(n>k)

def scalar_count(n,k):
    # Unlabeled graphs, y_i=0. Group vertex permutations by cycle type.
    full = (1<<(n*(n-1)//2))-1
    d = {full:1}
    for a,j in partitions(n,k):
        h = pair_mask(n,a)
        for f,mult in list(d.items()):
            if mult:
                d[f&h] = d.get(f&h,0)-mult
    out = Counter()
    by_type = Counter()
    for perm,vertices in zip(pair_permutations(n),permutations(range(n))):
        pattern = pair_orbits(perm)
        t = tuple(sorted(b.bit_count() for b in pair_orbits(vertices)))
        if t in by_type:
            by_type[t][1]+=1
        else:
            by_type[t]=[pattern,1]
    for pat,mult in by_type.values():
        t = len(pat)
        out[t] += mult*(1<<t)
        for f,c in d.items():
            if c:
                r = sum((b&f)==b for b in pat)
                out[t] -= mult*c*(1<<r)
    assert sum(out.values())%factorial(n)==0
    return sum(out.values())//factorial(n)

def brute(n,k):
    pairs = list(combinations(range(n),2))
    group = pair_permutations(n)
    left = set(range(1<<len(pairs)))
    out = Counter()
    while left:
        f = left.pop()
        e = [t for t in range(len(pairs)) if f>>t&1]
        for p in group:
            left.discard(sum(1<<p[t] for t in e))
        colors=[]
        for j in range(1,k+1):
            val = sum(len(set(a))==j and all(a[pairs[t][0]]!=a[pairs[t][1]] for t in e)
                      for a in product(range(j),repeat=n))
            assert val%factorial(j)==0
            colors.append(val//factorial(j))
        out[len(e),tuple(colors)] += 1
    return dict(out)

if __name__=='__main__':
    for n in range(1,6):
        for k in range(1,n+1):
            d,size = exact_distribution(n,k)
            assert d == brute(n,k)
            assert scalar_count(n,k)==sum(u for (i,b),u in d.items() if any(b))
        print('All profile counts agree for n =',n)
    for n in range(3,7):
        out = scalar_count(n,3)
        assert out == [4,10,29,119][n-3]
        print('Unlabeled 3-colorable graphs, n =',n,':',out)
    d,size = exact_distribution(4,3)
    p = Counter()
    for (e,b),n in d.items():
        if any(b):
            p[e]+=n
    print('By edge count, n=4, k=3:',[p[i] for i in range(7)])
    assert [p[i] for i in range(7)]==[1,1,2,3,2,1,0]
