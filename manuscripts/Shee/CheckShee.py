"""Checks the interval counts and the end vertices of each path in the construction."""
def test(n,m):
    q=n+m-1
    if (n,m) in ((4,3),(3,10)):
        cycle,tail=([0,4,5,1],[6,2,3]) if n==4 else ([0,8,1],[2,9,3,7,12,6,11,5,10,4])
        assert sorted(cycle+tail)==list(range(q+1))
        assert {(x+y)%q for x,y in zip(cycle+tail[:-1],cycle[1:]+cycle[:1]+tail[1:])}==set(range(q))
        return 'direct'
    if n%2:
        k=n//2
        h,r=divmod(m,4)
        if h==0:
            sizes=[(k+1,k),(m-1,1)]
            ends=[('x',0),('x',0)]
            bridges=[(0,0)]
        else:
            x,y,z,w=h-(r==0),h+(r>=2),h+(r==3),h+1
            delta=int(r==2)
            d=k if k<=z else 0
            sizes=[(d+delta,d+1-delta),(x,y)]
            ends=[('x' if delta else 'y',0),None]
            if d==0:
                sizes.append((k,k))
                ends.append(('x',k-1-x if delta else y))
                bridges=[(0,2),(2,0),(1,3)]
                b,c=(0,h-1) if r==3 else (y-1,0)
            else:
                bridges=[(0,0),(1,2)]
                b,c=y-1,k-(r==3)
                if r!=3 and h==2*k:
                    b-=1;c+=1
            sizes.append((z,w))
            ends[1]=('y' if y>x else 'x',y-1-b)
            ends.append(('y',c))
            assert b+c==d+w-2+delta
    else:
        if n<=10 or m>=n//2+2:return 'cited'
        s=n//4
        if n%4==0:
            h,r=divmod(m,2)
            delta=h+r-2
            i,j=max(-delta,0),max(delta,0)
            sizes=[(s,s),(s,s),(h,h+r-1),(1,0)]
            ends=[('x',i),('y',j),('x' if r==0 else 'y',h-1),('x',0)]
            bridges=[(0,1),(1,0),(2,3)]
        elif m==2:
            sizes=[(s+1,s),(1,1),(s,s+1)]
            ends=[('x',1),('x',0),('y',0)]
            bridges=[(0,2),(2,0)]
        else:
            a=(m-1)//2;e=m-2*a
            j=int(2*a==s)
            sizes=[(s+1,s),(s+1,s),(a,a),(e-1,1)]
            ends=[('x',a+j),('x',j),('x',a-1),('y',0)]
            bridges=[(0,1),(1,0),(2,3)]
    T=sum(u for u,v in sizes)
    s,t=0,T
    slots=[];first=[];last=[]
    for (u,v),(part,i) in zip(sizes,ends):
        assert abs(u-v)<=1
        assert (u>=v if part=='x' else v>=u)
        assert 0<=i<max(u,v)
        if u!=v and max(u,v)>1:assert 2*i!=max(u,v)-1
        first.append((s if part=='x' else t)+i)
        last.append((s if u>v or u==v and part=='y' else t)+max(u,v)-1-i)
        s+=u;t+=v
        slots.append((s+t-1)%q)
    assert s==T and t==q+1
    assert sorted(slots[:-1])==sorted((last[i]+first[j])%q for i,j in bridges)
    return 'checked'
if __name__=='__main__':
    from collections import Counter
    if not __debug__:raise RuntimeError("Please run without -O")
    cnt=Counter()
    for n in range(3,351):
        for m in range(2,501):
            try:cnt[test(n,m)]+=1
            except AssertionError:
                print(n,m);raise
    print(cnt)

