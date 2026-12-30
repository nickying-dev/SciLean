"""Verify the trail construction in Bishop.tex on a range of boards.
Python 3 only. The paper does not rely on the computation.
"""
from math import gcd

def route(m,n,odd=False):
    M,N=m-1,n-1
    g=gcd(M,N)
    if odd and g%2:
        if M%2:
            return [(M-x,y) for x,y in route(m,n)]
        return [(x,N-y) for x,y in route(m,n)]
    if not odd and g%2==0:
        raise ValueError('The four-corner class has no spanning trail')
    h=(g+1)//2
    neigh={}
    for x in range(M+1):
        for y in range(N+1):
            if (x+y)%2 != odd:
                continue
            neigh[x,y]={(x+i,y+j) for i,j in ((1,1),(1,-1),(-1,1),(-1,-1))
                         if 0<=x+i<=M and 0<=y+j<=N}
    def point(u,v):
        # For the odd class, shift each coordinate by a half.
        return (u+v+int(odd),u-v)
    def remove(p,q):
        x,y=point(*p)
        X,Y=point(*q)
        a,b=(1 if x<X else -1),(1 if y<Y else -1)
        while (x,y)!=(X,Y):
            neigh[x,y].remove((x+a,y+b))
            neigh[x+a,y+b].remove((x,y))
            x+=a
            y+=b
    corners=[]
    switches=set()
    k=h//2
    if odd:
        if h==1:
            corners=[(0,-1),(0,0)]
        else:
            corners=[(0,0)]
            for j in range(k):
                u=h-k+j
                corners.extend([(u,j),(u,j+1 if j+1<k or h%2 else u)])
            if h%2:
                corners.append((k,k))
    elif h<4:
        switches={point(i,0) for i in range(1,h)}
    else:
        corners=[(k,0),(2*k-1,0)]
        for j in range(1,k):
            corners.extend([(2*k-j,j),(2*k-1-j,j)])
        corners.append(corners[0])
        if h%2:
            switches={point(2*k,0)}
    for p,q in zip(corners,corners[1:]):
        remove(p,q)
    ends=[p for p in neigh if len(neigh[p])==1]
    assert len(ends)==2
    prev=ends[0]
    curr=next(iter(neigh[prev]))
    path=[prev,curr]
    while len(neigh[curr])!=1:
        options=neigh[curr]-{prev}
        if len(options)==3:
            if curr in switches:
                nxt=next(p for p in options if p[0]==prev[0])
            else:
                nxt=(2*curr[0]-prev[0],2*curr[1]-prev[1])
        else:
            assert len(options)==1
            nxt=next(iter(options))
        path.append(nxt)
        assert len(path)<=m*n
        prev,curr=curr,nxt
    return path

def verify(m,n,odd):
    trail=route(m,n,odd)
    squares={(x,y) for x in range(m) for y in range(n) if (x+y)%2==odd}
    assert set(trail)==squares
    edges=set()
    directions=[]
    for p,q in zip(trail,trail[1:]):
        assert abs(p[0]-q[0])==abs(p[1]-q[1])==1
        directions.append((p[0]-q[0],p[1]-q[1]))
        key=tuple(sorted((p,q)))
        assert key not in edges
        edges.add(key)
    stops=[trail[0]]+[trail[i] for i in range(1,len(directions))
                       if directions[i]!=directions[i-1]]+[trail[-1]]
    g=gcd(m-1,n-1)
    h=(g+1)//2
    expected=(m+n+h-4 if g%2==0 else
              m+n-3+(2*((h+1)//2) if h!=1 else 0))
    assert len(stops)==expected+1
    return stops

if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Switch on assertions.')
    count=0
    for m in range(2,43):
        for n in range(2,m+1):
            for odd in [True,False]:
                if not odd and (m%2 and n%2):
                    continue
                verify(m,n,odd)
                count+=1
    print(count,'board and colour choices verified.')
    for m in [8,10,14]:
        stops=verify(m,m,False)
        print(m,'x',m,':',len(stops)-1,'moves, stops indexed from 0:',stops)

