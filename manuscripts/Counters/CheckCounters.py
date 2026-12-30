"""Independent checks for Prescribed Positions in a Counter-Stacking Problem.
Python 3.10+, no dependencies. A 1 marks a final position. The first
part implements the automaton at p=2. The second plays on numbered sites,
without using any cuts, and compares the entire sets of final words.
"""
from itertools import product
from functools import lru_cache
from collections import deque, Counter
# '-' denotes a target on the left, '+' a target on the right.
# The nonnegative integer is the weight already crossed.
def transitions(q,coin):
 @lru_cache(None)
 def go(s,x):
  ans=set()
  a=-1 if x else 1
  for i in range(len(s)+1):
   for close in [False, True]:
    if close and (i==len(s) or s[i]!=(-a,q)):continue
    r=[]
    for j,(d,b) in enumerate(s):
     if close and j==i:continue
     if not close and j==i:r.append((a,0))
     v=b+(1 if j<i else (1+coin if x else 0))
     if v>q:break
     r.append((d,v))
    else:
     if not close and i==len(s):r.append((a,0))
     if all(sum(b==d for b,c in r)<=q+1 for d in [-1,1]):
      ans.add(tuple(r))
  return ans
 return go
def reachable(q,coin):
 go=transitions(q,coin)
 seen={():0}
 todo=deque([()])
 edges=[]
 while todo:
  s=todo.popleft()
  e=[]
  for b in [0,1]:
   l=go(s,b)
   for t in l:
    if t not in seen:seen[t]=len(seen);todo.append(t)
   e.append(sorted(seen[t] for t in l))
  edges.append(e)
 return edges
def trim(e):
 R=[[] for _ in e]
 for i,(l,m) in enumerate(e):
  for j in l+m:R[j].append(i)
 live={0};todo=[0]
 while todo:
  for j in R[todo.pop()]:
   if j not in live: live.add(j);todo.append(j)
 return {i:[[j for j in l if j in live] for l in e[i]] for i in live}
def determinize(e):
 seen={(0,):0}
 todo=deque(seen)
 adj=[];final=[]
 while todo:
  s=todo.popleft()
  if 0 in s:final.append(len(adj))
  v=[]
  for b in [0,1]:
   t=tuple(sorted({k for j in s for k in e[j][b]}))
   if t not in seen:
    seen[t]=len(seen);todo.append(t)
   v.append(seen[t])
  adj.append(v)
 return adj,final
def minimize(e,final):
 b=[int(i in final) for i in range(len(e))]
 while True:
  classes={}
  c=[]
  for i,(u,v) in enumerate(e):
   k=(b[i],b[u],b[v])
   c.append(classes.setdefault(k,len(classes)))
  if c==b:break
  b=c
 E=[None]*len(classes)
 for i,(u,v) in enumerate(e):E[b[i]]=(b[u],b[v])
 return E,{b[x] for x in final}
def sequence(adj,F,K):
 v=Counter({0:1});a=[]
 for i in range(2*K+1):
  if i%2==0:a.append(sum(v[j] for j in F))
  w=Counter()
  for j,m in v.items():
   for t in adj[j]:w[t]+=m
  v=w
 return a

def direct(n,p,q,coin):
 todo=[(1,)*n]
 seen=set(todo)
 out=set()
 while todo:
  s=todo.pop()
  if 1 not in s:
   if all(x in (0,p) for x in s):
    out.add(tuple(int(x>0) for x in s))
   continue
  for i,x in enumerate(s):
   if x!=1:continue
   for d in (-1,1):
    j=i;v=0
    while v<=q:
     j+=d
     if not 0<=j<n:break
     if not s[j]:continue
     if v==q and s[j]<p:
      a=list(s)
      a[i]=0;a[j]+=1
      t=tuple(a)
      if t not in seen:
       seen.add(t);todo.append(t)
     v+=s[j] if coin else 1
 return out
def accepts(A,F,y):
 j=0
 for x in y:j=A[j][x]
 return j in F
def extreme(n,coin):
 if coin:return tuple(map(int,'010100'+'01'*(n-4)+'11'))
 return tuple(map(int,'000'+'10'*(n-3)+'111'))
def positions(w):return [i+1 for i,b in enumerate(w) if b]
def check(coin):
 E=reachable(2,coin)
 U=trim(E)
 A,F=determinize(U)
 B,G=minimize(A,F)
 print("Rule",1 if coin else 2)
 print("Reachable, live, deterministic, minimized:",len(E),len(U),len(A),len(B))
 print("Counts, k=0..19:",sequence(B,G,19))
 assert sequence(B,G,25)==sequence(A,F,25)
 for n in range(1,8):
  ref=direct(2*n,2,2,coin)
  words={y for y in product([0,1],repeat=2*n) if accepts(B,G,y)}
  assert ref==words
  if words:
   r=extreme(n,coin)
   assert r in words
   assert all(all(x<=y for x,y in zip(positions(w),positions(r))) for w in words)
  print(n,len(words))
def reverse(t,p):
 k=2*t+2
 s=[p]*k
 def send(i,d):
  v=0;j=i
  while v<t*p:
   j+=d
   assert 0<=j<len(s)
   v+=s[j]
  assert v==t*p and s[i]>=2
  s[i]-=1
  s.insert(j+int(d==1),1)
 for _ in range(p-1):send(0,1)
 for _ in range(p-1):send(t+p,1)
 for i in range(1,t+1):
  j=s.index(p)
  for _ in range(p-1):send(j,1)
  send(len(s)-1-s[::-1].index(p),-1)
 while max(s)>1:send(next(i for i,x in enumerate(s) if x>1),-1)
 assert s==[1]*(k*p)
if __name__=='__main__':
 for c in (True,False):check(c)
 for t in range(1,20):
  for p in range(2,15):reverse(t,p)
 print("Reverse construction checked for 247 pairs.")

