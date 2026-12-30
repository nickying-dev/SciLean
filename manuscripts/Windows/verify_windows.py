"""Independent finite tests for Uniform Colorings of the Square Lattice.

All arrays here are binary. Each row is an integer with its low bit at x=0.
This script is supplementary and is not used in the proof.
"""
from itertools import product
from math import gcd, lcm, comb
from collections import defaultdict, Counter


def bit(row, x):
    return (row >> x) & 1


def cell(B, x, y):
    return bit(B[y], x)


def cyclic_rows(N, w):
    return [tuple(sum(bit(r, (i+j) % N) for j in range(w)) for i in range(N))
            for r in range(1 << N)]


def enumerate_direct(N, m, n):
    """Generate by the actual horizontal and vertical window sums.

    At a row y>=h, compare the rectangle ending at y and its translate up by
    one. The departing and arriving row must have identical w-term sums at
    every column. This condition and the first h rows suffice as h divides N.
    """
    assert N % m == N % n == 0
    orientations = ((m,n), (n,m)) if m != n else ((m,n),)
    sums = {w: cyclic_rows(N,w) for w,h in orientations}
    rows = range(1 << N)
    lookup = {w: defaultdict(list) for w in sums}
    for w in sums:
        for r in rows:
            lookup[w][sums[w][r]].append(r)

    def search(B):
        y = len(B)
        if y == N:
            yield B
            return
        required = [(w,sums[w][B[y-h]]) for w,h in orientations if y >= h]
        options = rows if not required else lookup[required[0][0]][required[0][1]]
        for r in options:
            if any(sums[w][r] != v for w,v in required[1:]):
                continue
            C = B + (r,)
            fail = False
            for w,h in orientations:
                if y+1 == h:
                    a = sum(sums[w][row][0] for row in C)
                    if any(sum(sums[w][row][i] for row in C) != a for i in range(1,N)):
                        fail = True
                        break
            if not fail:
                yield from search(C)

    return search(())


def supported_changes(B,d,N,x,column):
    """Binary permutations specified by the classes on which the color flips."""
    L = len(B)
    vals = lambda i: cell(B,x,i) if column else cell(B,i,x)
    valid = [s for s in range(d) if all(vals(y)==vals(s) for y in range(s,L,d))]
    for choice in product((0,1),repeat=len(valid)):
        S = [s for s,flip in zip(valid,choice) if flip]
        if 2*sum(vals(s) for s in S) != len(S):
            continue
        mask = sum(1 << ((y%L)*L+x if column else x*L+(y%L))
                   for s in S for y in range(s,L,d))
        actual = sum(1 << (y*N+x+L if column else (x+L)*N+y)
                     for s in S for y in range(s,N,d))
        yield mask,actual


def generate(N,m,n,templates):
    """Count the masks by generating the torus straight from the formula."""
    L,d = lcm(m,n), gcd(m,n)
    assert N==2*L
    out = set()
    for B in templates:
        F = sum(1 << (y*N+x) for x in range(N) for y in range(N)
                if cell(B,x%L,y%L))
        choices = [list(supported_changes(B,d,N,i,c))
                   for c in (True,False) for i in range(L)]
        for changes in product(*choices):
            marked = 0
            Z = F
            for mask,actual in changes:
                if marked & mask:
                    break
                marked |= mask
                Z ^= actual
            else:
                assert Z not in out
                out.add(Z)
    return out


def as_int(B):
    return sum(r << (i*len(B)) for i,r in enumerate(B))


def balanced_block(B,a):
    return len({sum(cell(B,x,y) for x in range(a)) for y in range(a)}
                | {sum(cell(B,x,y) for y in range(a)) for x in range(a)})==1


def check_coprime(m,n):
    N=m*n
    A=set(as_int(B) for B in enumerate_direct(N,m,n))
    expected=set()
    for a in (m,n):
        for B in product(range(1<<a), repeat=a):
            if balanced_block(B,a):
                expected.add(sum(1 << (y*N+x) for x in range(N) for y in range(N)
                                 if cell(B,x%a,y%a)))
    assert A==expected
    print((m,n), N, "coprime classification", len(A))


def check_periods(m,n):
    L,d = lcm(m,n),gcd(m,n)
    N=2*L
    templates=list(enumerate_direct(L,m,n))
    predicted=generate(N,m,n,templates)
    actual=set()
    types=Counter()
    for B in enumerate_direct(N,m,n):
        actual.add(as_int(B))
        horiz=all(r%(1+(1<<L))==0 for r in B)
        vert=B[:L]==B[L:]
        types[(horiz,vert)] +=1
        if d==2:
            assert horiz or vert
    assert predicted==actual
    if m==n==2:
        assert len(actual)==2*(2+2**(N//2))**2-16
    print((m,n),N,"templates",len(templates),"direct=generated",len(actual),
          "periods",sorted(types.items()))


if __name__ == '__main__':
    check_coprime(2,3)
    check_periods(2,2)
    check_periods(3,3)
    check_periods(2,4)
    for k in range(2,51):
        c=1
        for s in range(1,201):
            v=c*s//((s-1)//k+1)
            if s>1:
                assert v**(s-1)>c**s
            c=v
    print("Monotonicity checked exactly for 2 <= k <= 50 and 1 <= s <= 200.")
