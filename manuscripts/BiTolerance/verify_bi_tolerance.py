"""Independent finite checks for The Dimension of Posets of Given Height and Interval Dimension.

The proof does not depend on these checks. All interval comparisons and all tests
of the cut lemma below are exact. Run with Python 3.9+ and assertions enabled.
"""
from fractions import Fraction
from itertools import combinations, product
from collections import defaultdict


def verify_cuts(h):
    # Enumerate color partitions up to color permutations by restricted-growth words.
    # Every partial color is a set of arcs with disjoint sets of starts and ends.
    edges = list(combinations(range(h), 2))
    colors = []
    count = 0

    def check():
        nonlocal count
        count += 1
        cuts = [set() for _ in range(h-1)]
        for c, group in enumerate(colors):
            for i, j in group:
                for x in range(i, j):
                    cuts[x].add(c)
        cost = sum(map(len, cuts))
        components = []
        for c in range(len(colors)):
            size = 0
            for cut in cuts+[set()]:
                if c in cut:
                    size += 1
                elif size:
                    components.append(size)
                    size = 0
        assert cost == sum(components)
        weighted = Fraction()
        for k in range(1, h):
            b = sum(z+1 for z in components if z >= k)
            # Convexity and the code bound of Lemma 3.1 in integer form.
            residue_sizes = [len(range(i,h,k)) for i in range(k)]
            prod = 1
            for size in residue_sizes:
                prod *= size ** size
            assert (1 << b) >= prod
            assert prod * k**h >= h**h
            weighted += Fraction(b, k*(k+1))
        assert weighted == cost

    def search(e):
        if e == len(edges):
            check()
            return
        i, j = edges[e]
        for group in colors:
            if all(b != i and a != j for a, b in group):
                group.append((i,j))
                search(e+1)
                group.pop()
        colors.append([(i,j)])
        search(e+1)
        colors.pop()

    search(0)
    print('h =',h,'proper shift colorings up to permutations =',count)


def grid(d, h, M):
    m, n = h-1, 2*h
    scale = n + 1

    def cells(K):
        return {z+(w-sum(z),) for z in product(range(-K,K+1), repeat=d-1)
                for w in range(m*(d-1))}

    B = cells(M)
    core = cells(M-m)
    boundary = defaultdict(list)
    assert len(B) == m*(d-1)*(2*M+1)**(d-1)

    def less(x,y):
        return all(b < c for (_,b),(c,_) in zip(x,y))

    for j in range(d):
        covered = set()
        for z in B:
            if sum(z) >= d-1:
                continue
            row = [tuple(a + t*(i != j) for i,a in enumerate(z)) for t in range(h)]
            cells_of_row = set(row[:m])
            if not cells_of_row <= B:
                continue
            assert not cells_of_row & covered
            covered.update(cells_of_row)

            def element(s, a, b):
                ret = tuple((scale*u+a,scale*u+b) if q==j else (scale*u,scale*u)
                            for q,u in enumerate(row[s]))
                rank = sum(x//scale for x,_ in ret)
                assert 0 <= rank < h*(d-1)
                return ret

            chain = [element(s, 2*s+1, 2*s+2) for s in range(h)]
            assert all(less(a,b) for a,b in combinations(chain,2))
            for s,t,u in combinations(range(h),3):
                x,y,w = element(s,1,2),element(t,2,3),element(u,3,4)
                assert less(x,w) and not less(x,y) and not less(y,w)
            for s,t in combinations(range(h),2):
                x,y = element(s,1,2),element(t,2,3)
                assert not less(x,y) and not less(y,x)
                for v in row[s:t]:
                    boundary[v].append((j,x,y))
        assert core <= covered

    conflict_count = 0
    for pairs in boundary.values():
        for (j,x,y),(k,w,z) in combinations(pairs,2):
            if j != k:
                assert less(x,z) and less(w,y)
                conflict_count += 1
    assert conflict_count
    print('d,h,M =', (d,h,M), 'cells =', len(B),
          'cross-direction conflicts =', conflict_count)


if __name__ == '__main__':
    for h in range(2,6):
        verify_cuts(h)
    for params in [(2,2,2),(2,7,8),(3,4,5),(4,3,3),(5,3,3)]:
        grid(*params)
    print('All finite checks passed.')

