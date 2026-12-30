"""Test the direct inverse Tait construction and exact small-instance distances."""


def moved(w,j):
    i=w.index('.')
    assert 0<=j<len(w)-1 and abs(i-j)>=2
    a=list(w)
    a[i:i+2]=w[j:j+2][::-1]
    a[j:j+2]='..'
    return ''.join(a)


def solution(n,e):
    w='..'+'AB'*n+'A'*e
    m,d=divmod(n,2)
    a=(m-1)//2
    b=m-1-a
    # Indices of pairs are one-based. Positions on the board start at zero.
    selected=[2+2*t for t in range(a)]
    if d:
        selected.append(2+2*a)
    selected.extend(3+2*a+d+2*t for t in range(b))
    selected.append(n)
    actions=[2*i for i in selected]+[1]
    for j in actions:
        w=moved(w,j)
    L='B..'+'BBAA'*a+'B'*(1+d)
    R='A'*(1+d)+'BBAA'*b+'A'*(1+e)
    assert w==L+R
    for _ in range(a+b):
        if w.index('.')<len(L):
            j=w.rindex('BB',len(L))
        else:
            j=w.index('AA',0,len(L))
        w=moved(w,j)
        actions.append(j)
    j=0 if w.index('.')<len(L) else len(w)-2
    w=moved(w,j)
    actions.append(j)
    final='B'*n+'A'*(n+e)
    assert w in ('..'+final,final+'..')
    assert len(actions)==n+1
    return actions


def ball(starts,radius):
    found=dict.fromkeys(starts,0)
    frontier=set(starts)
    for d in range(1,radius+1):
        layer=set()
        for w in frontier:
            i=w.index('.')
            for j in range(len(w)-1):
                if abs(i-j)<2:
                    continue
                v=moved(w,j)
                if v not in found:
                    layer.add(v)
        for v in layer:
            found[v]=d
        frontier=layer
        if not frontier:
            break
    return found


def distance(n,e):
    start='..'+'AB'*n+'A'*e
    A='A'*(n+e)
    B='B'*n
    targets=('..'+A+B,'..'+B+A,A+B+'..',B+A+'..')
    d=n+1 if n>=4 else 16
    L=ball([start],d//2)
    R=ball(targets,d-d//2)
    common=L.keys()&R.keys()
    return min((L[w]+R[w] for w in common), default=None)


if __name__=='__main__':
    for n in range(4,201):
        for e in (0,1):
            solution(n,e)
    print('Constructions checked for n=4,...,200 and both lengths.')
    for n in range(1,9):
        d=[distance(n,e) for e in (0,1)]
        print('n =',n,'distances',d)
        if n>=4:
            assert d==[n+1,n+1]

def score(w):
    return sum(x==y!='.' for x,y in zip(w,w[1:]))


def finite_test(n,e,margin):
    # Optional check on a finite interval. Bounds for arbitrary moves on
    # the integer line are proved independently in the paper.
    w='.'*margin+'AB'*n+'A'*e+'.'*margin
    target=2*n+e-2
    states={w}
    for k in range(1,n+1):
        layer=set()
        for word in states:
            vacant=[i for i in range(len(w)-1) if word[i:i+2]=='..']
            occupied=[i for i in range(len(w)-1) if '.' not in word[i:i+2]]
            s=score(word)
            def bond(i):
                return int(0<=i<len(word)-1 and word[i]==word[i+1]!='.')
            for j in occupied:
                loss=bond(j-1)+bond(j+1)
                for i in vacant:
                    left=int(i>0 and i-2!=j and word[i-1]==word[j+1])
                    right=int(i+2<len(word) and i+2!=j and word[i+2]==word[j])
                    if s-loss+left+right+2*(n-k)<target:
                        continue
                    t=list(word)
                    t[i:i+2]=word[j:j+2][::-1]
                    t[j:j+2]='..'
                    v=''.join(t)
                    assert score(v)==s-loss+left+right
                    layer.add(v)
        states=layer
    for v in states:
        x=v.strip('.')
        assert x not in ('A'*(n+e)+'B'*n,'B'*n+'A'*(n+e))


if __name__=='__main__':
    for n in range(4,9):
        for e in (0,1):
            finite_test(n,e,5)
    print('No n-move solution for n=4,...,8, both lengths, five spare places on each side.')

