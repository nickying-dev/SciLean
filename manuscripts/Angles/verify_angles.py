# Check the 20 displayed representatives in Angles.tex using only that file.
from pathlib import Path
from collections import Counter, defaultdict
import re

data=Path(__file__).with_name("Angles.tex").read_text(encoding="utf8")
examples=re.findall(r'([1-6])&\\texttt\{([a-zA-Z0-9+-]{32,64})\}',data)
assert len(examples)==20
alphabet='0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ+-'
maxima=[26,28,38,32,24,18]
angles=[]
open_sets=set()
patterns=defaultdict(set)
def delta(i,j):
    return j//8-i//8,j%8-i%8
def rot(i):
    return (7-i%8)*8 + i//8
def mirror(i):
    return (i//8)*8 + (7-i%8)
def transforms(p):
    for _ in range(4):
        yield p
        yield tuple(map(mirror,p))
        p=tuple(map(rot,p))
def shape(p):
    steps=[delta(i,j) for i,j in zip(p,p[1:])]
    return tuple(sorted(tuple(sorted(p[i:i+4])) for i in range(61)
                        if steps[i]==steps[i+1]==steps[i+2]))
for label,word in examples:
    t=int(label)
    p=tuple(alphabet.index(c) for c in word)
    if len(p)==32:
        assert p[:2]==(0,10) and p[-1]==46
        p=p+tuple(63-i for i in p)
        assert sorted(p)==list(range(64))
        count=Counter()
        for j,x in enumerate(p):
            a,b=delta(x,p[j-1])
            c,d=delta(x,p[(j+1)%64])
            assert sorted((abs(a),abs(b)))==[1,2]
            count[a*c+b*d]+=1
        assert count[[4,3,0,-3,-4,-5][t-1]]==maxima[t-1]
        angles.append(t)
    else:
        assert sorted(p)==list(range(64))
        for i,j in zip(p,p[1:]):
            assert sorted(map(abs,delta(i,j)))==[1,2]
        assert len(shape(p))==10
        key=min(min(w,w[::-1]) for w in transforms(p))
        assert p==key and key not in open_sets
        open_sets.add(key)
        patterns[t].add(min(shape(w) for w in transforms(p)))
assert angles==[1,2,3,4,5,6]
assert len(open_sets)==14 and len(patterns)==6
assert all(len(a)==1 for a in patterns.values())
assert len(set.union(*patterns.values()))==6
print("All six angle and fourteen line examples verified.")
