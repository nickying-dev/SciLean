"""Exact checks for VertexAndLineGroups.tex (Python 3.10+, standard library).

The first check computes the polynomial by two independent routes: the orbit
partition poset and a list of all labeled graphs. The second check explicitly
relabels edges, so it tests both normalization factors in the joint formula.
"""

from itertools import combinations, permutations
from collections import Counter, defaultdict
from functools import lru_cache
from fractions import Fraction


@lru_cache(None)
def symmetric(n):
    return tuple(permutations(range(n)))


def conjugate(p, g):
    t = [0] * len(g)
    for i, j in enumerate(g):
        t[p[i]] = p[j]
    return tuple(t)


def orbits(actions, degree):
    seen = set()
    parts = []
    for i in range(degree):
        if i in seen:
            continue
        orbit = frozenset(g[i] for g in actions)
        parts.append(orbit)
        seen.update(orbit)
    return frozenset(parts)


def join(left, right):
    current = set(left)
    for part in right:
        meeting = {cell for cell in current if not part.isdisjoint(cell)}
        current -= meeting
        current.add(frozenset().union(*meeting))
    return frozenset(current)


def refines(left, right):
    return all(any(u <= v for v in right) for u in left)


def edge_images(perms, pairs):
    index = {p:i for i,p in enumerate(pairs)}
    return {g:tuple(index[tuple(sorted([g[i],g[j]]))] for i,j in pairs)
            for g in perms}


def stable(data, cell):
    return all(data[e] in cell for e in cell)


def all_partitions(images, q):
    base = frozenset(frozenset({i}) for i in range(q))
    parts = {base}
    for image in images.values():
        generated = join_all(base, image, q)
        parts |= {join(P,generated) for P in parts}
    return sorted(parts, key=len)


def join_all(base, image, q):
    P = base
    for i in range(q):
        P = join(P,[{i,image[i]}])
    return P


def verify(n):
    perms = symmetric(n)
    pairs = list(combinations(range(n),2))
    q = len(pairs)
    images = edge_images(perms,pairs)
    partitions = all_partitions(images,q)
    groups = {P:tuple(g for g in perms if all(stable(images[g],u) for u in P))
              for P in partitions}

    @lru_cache(None)
    def variable(H, e):
        stab = [g for g in H if images[g][e] == e]
        return min(tuple(sorted(conjugate(t,g) for g in stab)) for t in H)

    def monomial(H, P, edges):
        return tuple(sorted(variable(H,min(u)) for u in P if u <= edges))

    # The product corresponding to a coarser partition is expanded directly.
    def formula(H,P):
        upper = [Q for Q in reversed(partitions) if refines(P,Q)]
        mu = {}
        polynomial = Counter()
        for Q in upper:
            mu[Q] = 1 if P==Q else -sum(t for R,t in mu.items() if refines(R,Q))
            if not mu[Q]:
                continue
            product = Counter({():1})
            for cell in Q:
                m = monomial(H,P,cell)
                for old,c in list(product.items()):
                    product[tuple(sorted(old+m))] += c
            for old,c in product.items():
                polynomial[old] += mu[Q]*c
        return polynomial

    by_labels = defaultdict(Counter)
    edge_actions = {}
    by_classes = Counter()
    for mask in range(1<<q):
        edges = frozenset(i for i in range(q) if mask >> i & 1)
        H = tuple(g for g in perms if stable(images[g],edges))
        P = orbits([images[g] for g in H],q)
        assert H == groups[P]
        m = monomial(H,P,edges)
        by_labels[H][m] += 1
        if (H,m) not in edge_actions:
            edge_list = sorted(edges)
            edge_actions[H,m] = tuple(tuple(edge_list.index(images[g][e])
                                             for e in edge_list) for g in H)
        if not edges:
            continue
        if min(sum(1 << images[g][i] for i in edges) for g in perms) == mask:
            vertex_transitive = (n == 0 or len({g[0] for g in H}) == n)
            edge_transitive = len(m) == 1
            by_classes[vertex_transitive,edge_transitive,len(edges)] += 1

    from_formula = Counter()
    joint_count = 0
    for P,H in groups.items():
        F = formula(H,P)
        assert F == by_labels[H]
        # A single conjugate of H is enough in the sums over vertex groups.
        N = tuple(p for p in perms if all(conjugate(p,g) in H for g in H))
        if H != min(tuple(sorted(conjugate(p,g) for g in H)) for p in perms):
            continue
        normalized = Fraction(len(H),len(N))
        vertex_transitive = (n == 0 or len({g[0] for g in H}) == n)
        for m,c in F.items():
            if m and c:
                size = sum(len(H)//len(v) for v in m)
                from_formula[vertex_transitive,len(m)==1,size] += normalized*c

        # Up to six present edges, form all labelings realizing a particular
        # edge action on [size]. All epimorphisms with nonzero coefficients
        # arise from these labelings by the classification of transitive sets.
        by_target = defaultdict(dict)
        expected = Counter()
        for m,c in F.items():
            if not c:
                continue
            action = edge_actions[H,m]
            size = len(action[0])
            if size > 6:
                continue
            epimorphisms = {tuple(conjugate(p,g) for g in action)
                            for p in symmetric(size)}
            target = min(tuple(sorted(set(b))) for b in epimorphisms)
            expected[target] += c * normalized
            for b in epimorphisms:
                if tuple(sorted(set(b))) == target:
                    assert b not in by_target[target]
                    by_target[target][b] = c
        for K, surjections in by_target.items():
            size = len(K[0])
            normalizer = centralizer = 0
            for p in symmetric(size):
                if all(conjugate(p,g) in K for g in K):
                    normalizer += 1
                    if all(conjugate(p,g)==g for g in K):
                        centralizer += 1
            answer = normalized*Fraction(centralizer,normalizer)*sum(surjections.values())
            assert answer == expected[K] and answer.denominator == 1
            joint_count += 1
    assert from_formula == by_classes
    if n==5:
        H = tuple(g for g in perms if set(g[:2])=={0,1} and set(g[2:4])=={2,3})
        P = orbits([images[g] for g in H],q)
        t,u,v,w = [variable(H,pairs.index(e)) for e in [(0,1),(0,4),(2,4),(0,2)]]
        example = Counter()
        for letter in [u,v]:
            for term in [[],[t],[t,w],[t,t,w]]:
                example[tuple(sorted(term+[letter]))] += 1
        example[tuple(sorted([t,u,v]))] += 2
        example[tuple(sorted([t,w]))] += 2
        assert by_labels[H] == example
    print(f'n={n}: {1<<q} labeled graphs, {len(partitions)} partitions, '
          f'{joint_count} nonzero pairs checked with <=6 edges')


if __name__ == '__main__':
    for n in range(6):
        verify(n)
    print('All checks passed.')

