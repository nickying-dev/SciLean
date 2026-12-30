"""Independent exact checks for ComplementaryTrees.tex, Python 3.10+.

Run python verify_complementary_trees.py. Only the standard library is used.
The proof in the paper does not require the isomorphism enumeration below.
"""
from collections import defaultdict
from itertools import permutations, product
from math import prod


def graph(order, edges):
    rows = [0] * order
    for i, j in edges:
        assert i != j and not rows[i] >> j & 1
        rows[i] |= 1 << j
        rows[j] |= 1 << i
    return tuple(rows)


def complement(g):
    mask = (1 << len(g)) - 1
    return tuple(mask ^ (1 << i) ^ row for i, row in enumerate(g))


def leading_minors(g, shift=0):
    """Bareiss elimination. Laplacian principal submatrices are positive
    semidefinite. Once a leading minor vanishes, so do all larger ones."""
    m = len(g) if shift else len(g) - 1
    a = [[row.bit_count() + shift if i == j else -(row >> j & 1)
          for j in range(m)] for i, row in enumerate(g[:m])]
    previous, minors = 1, []
    for k in range(m):
        pivot = a[k][k]
        if not pivot:
            return minors + [0] * (m - k)
        for i in range(k+1, m):
            for j in range(k+1, m):
                a[i][j], residue = divmod(
                    a[i][j]*pivot - a[i][k]*a[k][j], previous)
                assert residue == 0
        minors.append(pivot)
        previous = pivot
    return minors


def trees(g):
    return leading_minors(g)[-1] if len(g) > 1 else 1


def canonical(g):
    """Order vertices by degree and the sorted degrees of their neighbors.
    Minimize the adjacency rows over all orders within each remaining class.
    Pairwise twins may be ordered arbitrarily since swapping them fixes g."""
    n = len(g)
    d = [row.bit_count() for row in g]
    nb = [tuple(j for j in range(n) if row >> j & 1) for row in g]
    cells = defaultdict(list)
    for i in range(n):
        cells[d[i], tuple(sorted(d[j] for j in nb[i]))].append(i)

    def orders(cell):
        if all((g[i] ^ g[j]) & ~((1 << i) | (1 << j)) == 0
               for i, j in zip(cell, cell[1:])):
            return [tuple(cell)]
        return permutations(cell)

    best = None
    for order in product(*(orders(cells[k]) for k in sorted(cells))):
        p = sum(order, ())
        inverse = [0] * n
        for i, j in enumerate(p):
            inverse[j] = 1 << i
        value = tuple(sum(inverse[j] for j in nb[i]) for i in p)
        if best is None or value < best:
            best = value
    return best


def extend(previous, n):
    graphs = set()
    # Delete a minimum-degree vertex to see that this gives every graph.
    for g in previous:
        for row in range(1 << (n-1)):
            h = tuple(x | ((row >> i & 1) << (n-1)) for i, x in enumerate(g))
            if all(x.bit_count() >= row.bit_count() for x in h):
                graphs.add(canonical(h + (row,)))
    return graphs


def check_small_graphs():
    sizes = [1, 2, 4, 11, 34, 156, 1044, 12346]
    graphs = {()}
    for n, size in enumerate(sizes, start=1):
        graphs = extend(graphs, n)
        assert len(graphs) == size
        pairs = 0
        for g in graphs:
            other = complement(g)
            a, b = trees(g), trees(other)
            m = sum(row.bit_count() for row in g)//2
            if (n, m) == (6, 8):
                assert a <= 37
            if (n, m) == (7, 10):
                assert a <= 119
            if (n, m) == (7, 11) and a and max(map(int.bit_count, g)) <= 5:
                if min(map(int.bit_count, g)) >= 2:
                    assert a >= 120
                else:
                    assert a >= 75 and a != b
            if a == b and g < canonical(other):
                pairs += 1
                # Both shifted determinants are monic of degree n
                # with zero constant term. Equality at n-1 positive integers
                # proves that the two Laplacian spectra agree.
                for k in range(1, n):
                    assert leading_minors(g, k)[-1] == leading_minors(other, k)[-1]
        assert pairs == (34 if n == 8 else 0)
        print(n, size, pairs)


def check_table():
    data = """
12 23 34 45 56 130 55 76 79 79 76 55
12 13 14 45 56 115 84 55 55 76 72 52
12 13 14 35 46 114 85 55 73 73 52 52
12 13 14 45 46 100 80 52 52 80 52 52
12 13 14 15 56 75 84 52 52 52 68 48
12 23 34 45 15 121 66 66 66 66 66 0
12 23 34 14 15 104 69 61 60 61 45 0
12 23 13 14 45 111 64 55 55 56 40 0
12 23 13 14 25 99 61 61 54 40 40 0
12 23 13 14 15 75 64 52 52 40 40 0
12 23 13 45 56 135 64 64 64 48 64 48
12 23 34 14 56 128 72 72 72 72 45 45
12 23 13 14 56 120 72 63 63 48 40 40
12 13 14 23 24 96 45 45 40 40 0 0
"""
    for line in data.strip().splitlines():
        row = line.split()
        edges = [(int(i)-1, int(j)-1) for i, j in row[:5]]
        d = graph(6, edges)
        assert trees(complement(d)) == int(row[5])
        for v, count in enumerate(row[6:]):
            b = graph(7, edges + [(6, i) for i in range(6) if i != v])
            assert trees(b) == int(count)


def check_constructions():
    eight = graph(8, [(i, j) for i in [6, 7] for j in range(1, 6)]
                  + [(0, 5), (1, 2), (3, 5), (4, 5)])
    assert leading_minors(eight) == [1, 3, 8, 24, 72, 240, 600]
    assert leading_minors(complement(eight)) == [6, 23, 88, 272, 520, 400, 600]
    later = ['bj', 'cfh', 'dij', 'ehj', 'gij', 'hij', 'hij', 'j', 'j', '']
    edges = [(i, ord(j)-97) for i, ys in enumerate(later) for j in ys]
    b = graph(10, edges)
    assert leading_minors(b) == [2, 7, 26, 97, 362, 1336, 4986, 17783, 59664]
    assert leading_minors(complement(b)) == [
        7, 35, 170, 791, 3447, 12994, 36246, 85307, 59664]
    a = [row.bit_count() + (v >= 5) for v, row in enumerate(b)]
    assert prod(a) == prod(10 - x for x in a)
    for t in range(1, 5):
        expanded = [(u*t+i, v*t+j) for u, v in edges
                    for i in range(t) for j in range(t)]
        expanded.extend((u*t+i, u*t+j) for u in range(5, 10)
                        for i in range(t) for j in range(i))
        g = graph(10*t, expanded)
        assert trees(g) == trees(complement(g)) == (
            59664 * t**(10*t-2) * prod(a)**(t-1))
        assert 10*t*(10*t-1)//2 - 2*len(expanded) == t*t


if __name__ == '__main__':
    check_table()
    check_constructions()
    print('order, number of isomorphism classes, unordered nonisomorphic pairs')
    check_small_graphs()
    print('All checks passed.')

