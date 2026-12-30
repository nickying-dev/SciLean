"""Direct decimal checks, requiring only Python 3 and the standard library."""
from math import isqrt

# Entries are n, r_1,...,r_7, j, r'_j. A zero j leaves the last pair unused.
ODD = """9 15107 1450 2840 1500 1600 1000 2000 2 1550
11 109143 1150 3040 1100 1600 1000 3000 2 1350
13 1104271 1690 1240 3110 2040 1000 2000 3 1260
15 25025771 1619 2496 1450 2847 3100 1470 3 2504
17 177234143 1230 2040 1100 1400 3000 2000 2 1270
19 1272485538 2490 1030 3000 1480 1000 3000 2 2510
21 11043060771 1690 1240 3110 2040 3000 1000 3 1260
23 128160607021 2460 2140 1480 2380 1000 2000 2 2540
25 1188786122107 2225 1246 1740 1630 1100 1600 3 1254
27 31082494932021 2450 2460 1100 1600 1000 2000 2 2550
29 150741216723038 1450 2660 1500 1600 3000 1000 2 1550
31 1629106196659521 2490 2243 1735 3017 2836 2469 2 2510
33 28499736700434962 1170 1640 1700 1990 2000 3000 2 1330
35 237532090767572107 2460 2140 1480 1290 2000 3000 2 2540
37 2219823741069121729 3150 1485 2693 2554 1012 2657 3 1515
39 16168547218013881012 2490 1030 2000 1480 1000 3000 2 2510
41 162149375552116910393 2460 1601 3022 1620 2002 1007 2 2540
43 2689355675471619622462 1467 1871 1486 2462 1962 1979 3 1879
45 23378315636314392082021 2212 2642 2281 2218 2338 2538 0 0
47 205529733724635307184521 1690 1591 2149 1457 2020 2648 0 0"""
# Entries are n, r_1,...,r_10.
EVEN = """10 34109 32046 79000 60100 70000 49000 60000 90000 90000 40000
12 337309 355554 60200 86300 84300 88600 60000 80000 40000 70000
14 7867194 3550408 93200 95200 50200 85700 70000 40000 70000 60000
16 67464941 76579446 74900 37500 73500 33400 90000 50000 80000 70000
18 685114941 799104446 99100 59200 93200 52100 70000 90000 50000 60000
20 6411956591 3748266754 32290 37810 62970 39360 89700 85510 60000 50000
22 72421192721 50324022014 65964 64903 92324 45269 98990 33540 77400 71900
24 493126136142 676560318593 61120 41930 85800 57900 62000 93000 80000 40000
26 3367255918641 3581399301454 62301 56690 92990 66449 35300 45400 70000 50100"""


def transpose(rows):
    return [''.join(col) for col in zip(*rows)]


def check(rows, symmetric):
    n = len(rows)
    assert all(len(w)==n for w in rows)
    assert (rows==transpose(rows))==symmetric
    for w in rows+transpose(rows):
        assert w[0]!='0' and isqrt(int(w))**2==int(w)


def read(rows):
    for line in rows.splitlines():
        yield list(map(int,line.split()))


def build(n, roots, b):
    m=len(roots)
    rows=[str(r*r) for r in roots[:b]]
    rows += [str(r*r)+'0'*(n-m) for r in roots[b:]]
    for k in range(m,n):
        rows.append(''.join(rows[i][k] for i in range(b))+'0'*(n-b))
    check(rows,True)
    return rows


if __name__=='__main__':
    for n, H, V in [
        (7,[2538,2000,2200],[2538,2020,2010]),
        (8,[5858,7707,7820,7430],[5971,7011,5755,4416]),
        (9,[21729,15000,14000],[20521,27000,16000])]:
        top=[str(x*x) for x in H]
        left=[str(x*x) for x in V]
        rows=top+[w+'0'*(n-len(H)) for w in transpose(left)[len(H):]]
        assert transpose(rows)[:len(V)]==left
        check(rows,False)
        print(n,'nonsymmetric')
    for n,*roots in read(EVEN):
        build(n,roots,2)
        print(n,'symmetric')
    for n,*roots,j,t in read(ODD):
        first=build(n,roots,1)
        if j:
            roots[j-1]=t
            second=build(n,roots,1)
            assert [(u+1,v+1) for u in range(n) for v in range(n)
                    if first[u][v]!=second[u][v]]==[(j,j)]
        print(n,'twins' if j else 'symmetric')

