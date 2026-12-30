"""Finite integer checks for OrderedPartitions.tex. Uses only Python 3."""
from itertools import combinations, permutations
from math import comb, factorial
from functools import lru_cache

def all_graphs(n, edge=False):
    pairs = list(combinations(range(n), 2))
    for mask in range(int(edge), 1 << len(pairs), 1 + int(edge)):
        yield [ij for i, ij in enumerate(pairs) if (mask >> i) & 1]

def by_blocks(n, edges, tau=False):
    # DP by first block. For tau the inner weight counts acyclic
    # orientations via inclusion-exclusion over the possible sources.
    adj = [0]*n
    for i, j in edges:
        adj[i] |= 1 << j
        adj[j] |= 1 << i
    independent = [True]*(1 << n)
    orientations = [1] + [0]*((1 << n)-1)
    dp = [[0]*(n+1) for _ in independent]
    dp[0][0] = 1
    for s in range(1, 1 << n):
        i = (s & -s).bit_length()-1
        independent[s] = independent[s ^ (1 << i)] and not s & adj[i]
        if tau:
            t = s
            while t:
                if independent[t]:
                    orientations[s] += (-1)**(t.bit_count()-1)*orientations[s ^ t]
                t = (t-1) & s
        t = s
        while t:
            if tau or independent[t]:
                w = orientations[t] if tau else 1
                for k in range(1, (s ^ t).bit_count()+2):
                    dp[s][k] += w*dp[s ^ t][k-1]
            t = (t-1) & s
    return dp[-1]

def by_cuts(n, edges):
    labels = {}
    b, t = [0]*(n+1), [0]*(n+1)
    for rho in permutations(range(n)):
        pos = [rho.index(i) for i in range(n)]
        orient = tuple(pos[i] < pos[j] for i,j in edges)
        w = labels.setdefault(orient, pos)
        a = sum(w[i] < w[j] for i,j in zip(rho, rho[1:]))
        for k in range(1, n+1):
            b[k] += comb(n-1-a,n-k)
            t[k] += comb(a,n-k)
    return b,t

def stretch(n, edges, m):
    parts = [range(m),range(m,2*m)] + [[2*m+i] for i in range(n-2)]
    return [(x,y) for i,j in edges for x in parts[i] for y in parts[j]]

def partition_masks(n, edges):
    # Enumerate independent partitions of F. On each block record whether
    # it meets the neighbourhood of u, of v, or both.
    nbs = [sum(1 << i for i in (0,1) if (i,j) in edges) for j in range(n)]
    def rec(j, blocks, masks):
        if j == n:
            yield tuple(sorted(masks))
            return
        for i, b in enumerate(blocks):
            if all((v,j) not in edges for v in b):
                yield from rec(j+1,blocks[:i]+[b+[j]]+blocks[i+1:],
                               masks[:i]+[masks[i]|nbs[j]]+masks[i+1:])
        yield from rec(j+1,blocks+[[j]],masks+[nbs[j]])
    return list(rec(2,[],[]))

@lru_cache(None)
def assign(blocks,r,s,l):
    if not blocks:
        return int(l == 0)
    head,*tail = blocks
    tail = tuple(tail)
    ans = 0
    if r and not head & 1:
        ans += r*assign(tail,r-1,s,l)
    if s and not head & 2:
        ans += s*assign(tail,r,s-1,l)
    if l:
        ans += l*assign(tail,r,s,l-1)
    return ans

def onto(m,r):
    return sum((-1)**(r-j)*comb(r,j)*j**m for j in range(r+1))

def by_palettes(n,edges,m):
    masks = partition_masks(n, edges)
    vals = [0]*(n+2*m-1)
    for r in range(1,m+1):
        for s in range(1,m+1):
            for l in range(n-1):
                k = r+s+l
                fl = sum(assign(b,r,s,l) for b in masks)
                vals[k] += comb(k,r)*comb(k-r,s)*fl*onto(m,r)*onto(m,s)
    return vals

if __name__ == '__main__':
    cut_checks = colour_checks = 0
    for n in range(1,6):
        for E in all_graphs(n):
            assert by_cuts(n,E) == (by_blocks(n,E),by_blocks(n,E,True))
            cut_checks += 1
            if (0,1) in E:
                for m in (1,2,3):
                    assert by_palettes(n,E,m) == by_blocks(n+2*m-2,stretch(n,E,m))
                    colour_checks += 1
    print('Ordered partitions and ascents:',cut_checks)
    print('Coefficients after replacing two adjacent vertices:',colour_checks)
    for t in range(20):
        A,B,C = 2,3*(t+4),(t+4)*(t+5)
        assert B*B-4*A*C == (t+4)*(t-4)
    print('Join discriminants checked through t = 19.')
