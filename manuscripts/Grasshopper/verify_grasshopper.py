"""Computational checks for Grasshopper.tex. They are not used in its proofs.

The alphabet > < + - stands for R L r l (signed vacancy shifts +2 -2 +1 -1).
The letter R in even_loop is only a separator between the two walks.
Run with Python 3.10 or later, with assertions enabled.
"""
from collections import deque
from itertools import permutations

def odd_path(m):
    a=m//2
    return ('>'*a+'+'+'<'*a+'-')*(a-1)+'>'*a+'+'+'<'*a+'+'+'>'*(a-1)+'-'*(m-3)+'<'
def opposite(m):
    a=m//2
    return ('>'*a+'+'+'<'*a+'-')*a+'>'*a+'+'
def even_path(m):
    a=m//2
    return ('>'*a+'-'+'<'*(a-1)+'-')*a
def even_loop(m):
    if m==4:return '>>-<+>R>+<-'
    a=m//2
    initial= ('>'*a+'-'+'<'*(a-1)+'-')*(a-2)
    return initial[:-1]+'+'+'>'*(a-1)+'R>'+'+'+'>'*(a-2)+'+<'+'-'*(m-5)+'<-'+'>'*(a-1)+'+'+'<'*(a-1)+'-'
ds={'>':2,'<':-2,'+':1,'-':-1}
def flip(w): return w.translate(str.maketrans('<>+-','><-+'))
def cut(w,g):
    p=0
    for i,x in enumerate(w):
        p+=ds[x]
        if p==g:return w[:i+1],w[i+1:]
    raise ValueError
def solve(n):
    e=n//2
    if n%2 and e%2:e+=1
    o=n-e
    if e%2:
        a,b=cut(odd_path(e),(e+1)//2)
        return flip(b)+opposite(o)+a
    else:
        left,C=even_loop(e).split('R')
        A,B=cut(left,e//2)
        U,V=cut(odd_path(o) if o%2 else even_path(o),o)
        return B+U+C+V+flip(A)
def run(w,n):
    seq=list(range(n+1));g=0;ans=[]
    assert w.count('>') + w.count('<') == (n-1)**2 // 4 if n%2 else w.count('>') + w.count('<') == n*(n-2)//4
    for q in w:
        k=(g+ds[q])%(n+1)
        ans.append(seq[k])
        seq[g],seq[k]=seq[k],0;g=k
    assert seq==[0]+list(range(n,0,-1)),(n,w,seq)
    assert len(ans)==((n*n+6*n-31) if n%2 else (n*n+4*n-16))//4,(n,w,len(ans))
    return ans


def check_short(n, labels):
    slots = list(range(n+1))
    g = 0
    for label in labels:
        k = slots.index(label)
        assert min((k-g)%(n+1),(g-k)%(n+1)) <= 2
        slots[g],slots[k] = slots[k],0
        g = k
    assert slots == [0]+list(range(n,0,-1))

def bfs_reversal(n):
    start=bytes(range(n+1))
    target=start[:1]+start[:0:-1]
    d={start:0}
    queue=deque([start])
    while queue:
        state=queue.popleft()
        if state==target:
            return d[state]
        g=state.index(0)
        for step in (1,-1,2,-2):
            t=(g+step)%(n+1)
            z=bytearray(state)
            z[t],z[g]=z[g],z[t]
            z=bytes(z)
            if z not in d:
                d[z]=d[state]+1
                queue.append(z)
    raise AssertionError

def change_blocks(a,b):
    assert a and b
    position = a
    s = []
    for t in range(2, a+b+1):
        left = a+t-2*min(a,t-1)-1
        right = a+t-2*max(1,t-b)+1
        start,stop = (left,right) if t%2==0 else (right,left)
        assert abs(start-position) == 1
        s.append('+' if start>position else '-')
        s.append(('>' if start<stop else '<')*(abs(start-stop)//2))
        position=stop
    assert abs(position-b)==1
    s.append('+' if b>position else '-')
    return ''.join(s)

def slide(x):
    return ('+'*x if x>=0 else '-'*(-x))

def stable(keys, threshold):
    if len(keys)<=1:
        return '',sum(k<threshold for k in keys)
    m=len(keys)//2
    x,a=stable(keys[:m],threshold)
    y,b=stable(keys[m:],threshold)
    # Return to the block boundary after sorting the right half.
    z=x+slide(m)+y
    if a<m and b:
        z+=change_blocks(m-a,b)+slide(-a-b)
    else:
        z+=slide(-m)
    return z,a+b

def linsort(keys):
    if len(keys)<=1:
        return ''
    threshold=sorted(keys)[len(keys)//2]
    word,m=stable(keys,threshold)
    lower=[x for x in keys if x<threshold]
    upper=[x for x in keys if x>=threshold]
    return word+linsort(lower)+slide(m)+linsort(upper)+slide(-m)

def cyclic_solution(target):
    # target[i] gives the slot prescribed to token i. Construct balanced
    # displacements independently of BFS by minimizing their sum of squares.
    n=len(target)
    d=[k-i for i,k in enumerate(target)]
    while max(d)-min(d)>n:
        i=d.index(min(d))
        j=d.index(max(d))
        d[i]+=n
        d[j]-=n
    t=[i+x for i,x in enumerate(d)]
    assert sum(t)==sum(range(n))
    w=linsort(t)
    t.sort()
    prefix=sum(x < t[-1]-n for x in t)
    first=next((i for i,x in enumerate(t) if x>t[0]+n), n)
    assert prefix<=first
    if prefix:
        combined=t[first:]+[x+n for x in t[:prefix]]
        w+=slide(first)+linsort(combined)+slide(-first)
    return w

def check_every_permutation(n):
    start=tuple(range(n))
    # Distances using cyclically adjacent transpositions, independent of the
    # physical vacancy. Slots here are coordinates modulo n.
    dist={start:0}
    queue=deque([start])
    while queue:
        t=queue.popleft()
        for i in range(n):
            u=list(t)
            u[i],u[i-1]=u[i-1],u[i]
            u=tuple(u)
            if u not in dist:
                dist[u]=dist[t]+1
                queue.append(u)
    assert max(dist.values())<=n*n//4
    for target in permutations(start):
        w=cyclic_solution(target)
        assert w.count('>')+w.count('<')==dist[target]
        # Physical board including the vacancy. Slot j corresponds to
        # physical vertex j+1 when the vacancy and marked gap have returned.
        slots=list(range(n+1))
        g=0
        for q in w:
            k=(g+ds[q])%(n+1)
            slots[g],slots[k]=slots[k],0
            g=k
        assert slots[0]==0
        assert all(slots[t+1]==i+1 for i,t in enumerate(target))

if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Run this script with assertions enabled.')
    small={2:[2,1,2],3:[1,3,1],4:[2,4,1,4,3,2],5:[1,5,1,2,4,2]}
    for n,labels in small.items():
        check_short(n,labels)
    for n in range(6,301):
        run(solve(n),n)
    print('Reversal lists and move counts verified for 2 <= n <= 300.')
    for n in range(2,9):
        expected=len(small[n]) if n<6 else len(solve(n))
        assert bfs_reversal(n)==expected
        print('Independent board BFS for n =', n, 'gives', expected, 'moves.')
    for n in range(3,9):
        check_every_permutation(n)
    print('All slot permutations on 3 to 8 tokens sorted using a minimum number of cyclic swaps.')

