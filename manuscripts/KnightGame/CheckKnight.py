"""Numerical checks of The Knight Game on a Torus, Python 3.10+.
All board comparisons use a separate binary row elimination. Coefficients
of a binary polynomial are bits, starting from the constant term.
"""
from functools import reduce

def brute(m, n, torus):
    moves = [(i,j) for i in range(-2,3) for j in range(-2,3)
             if i*i+j*j in (0,5)]
    pivots = {}
    for i in range(m):
        for j in range(n):
            row = 0
            for x,y in moves:
                if torus or 0 <= j+y < n:
                    row ^= 1 << (((i+x) % m)*n + (j+y)%n)
            while row:
                k = row.bit_length() - 1
                if k in pivots:
                    row ^= pivots[k]
                else:
                    pivots[k] = row
                    break
    return n*m-len(pivots)

def deg(p):
    return p.bit_length()-1

def divrem(a,b):
    assert b
    q = 0
    while a and deg(a)>=deg(b):
        s = deg(a)-deg(b)
        a ^= b<<s
        q |= 1<<s
    return q,a

def mod(a,b):
    return divrem(a,b)[1]

def mul(a,b):
    c = 0
    while a:
        if a&1:
            c ^= b
        a >>= 1
        b <<= 1
    return c

def inv(a,p):
    u,v = 1,0
    while p:
        q,r = divrem(a,p)
        a,p,u,v = p,r,v,u^mul(q,v)
    assert a==1
    return u

def gcd(a,b):
    while b:
        a,b = b,mod(a,b)
    return a

def oddpoly(j):
    assert j%2==1
    # P_(2r+1) = 1 + sum_{i=1}^r (x^i+x^(-i)).
    f,g,val = 0,2,1
    for _ in range(j//2):
        val ^= g
        f,g = g,(g<<1)^f
    return val

def tor(m,n):
    a,b = m&-m,n&-n
    P,Q = oddpoly(m//a),oddpoly(n//b)
    if P==1 or Q==1:
        return 0
    t = inv(2,P)
    A,B = 0,0
    for i in range(deg(Q),-1,-1):
        A,B = mod((A<<1)^B,P),mod(mul(A,t),P)^((Q>>i)&1)
    norm = (mul(B,B)<<1)^(mul(A,B)<<2)^mul(A,A)
    return 4*min(a,b)*(deg(gcd(P,norm))+deg(gcd(P,gcd(A,B))))

def cyl(m,n):
    H,r = divrem((1<<m)^1,(1<<(m&-m))^1)
    assert not r
    if H==1:
        return 0
    u = 2^inv(2,H)
    v = inv(u,H)
    def last(x,y):
        a,b,c,d = 0,0,x,y
        for _ in range(n):
            a,b,c,d = b,c,d,mod(a^mul(u,b^d)^mul(v,c),H)
        return c,d
    a,b = last(1,0)
    c,d = last(0,1)
    g = reduce(gcd,(a,b,c,d))
    if not g:
        return 2*deg(H)
    j,r = divrem(mul(a,d)^mul(b,c),g)
    assert r==0
    return deg(gcd(g,H))+deg(gcd(j,H))

def coeff(L,r):
    s = [0]
    for i in range(1,r+1):
        c = i*L[i] if i<len(L) else 0
        s.append(c-sum(L[j]*s[i-j] for j in range(1,min(i,len(L)))))
    return s[r]

def sharp(r,e,f):
    A,B,C = (coeff(L,r) for L in ([1,0,2],[1,2,2],[1,1,0,2,4]))
    return 2**r-2+A+(e+f)*(B-2)+e*f*(C-1)

if __name__=="__main__":
    for m in range(1,25):
        for n in range(1,25):
            assert brute(m,n,True)==tor(m,n),(m,n)
            assert brute(m,n,False)==cyl(m,n),(m,n)
    print("Both formulas verified for 1 <= m,n <= 24.")
    for r in range(1,11):
        vals=[]
        for e,f in ((1,1),(1,-1),(-1,-1)):
            m,n = 2**r-e,2**r-f
            h = sharp(r,e,f)
            assert tor(m,n)==h
            if r<=6:
                assert brute(m,n,True)==h
            vals.append(h)
        print(r,*vals)
    assert all(tor(11**j,11**j)==0 for j in (1,2,3))
    print("All checks passed.")
