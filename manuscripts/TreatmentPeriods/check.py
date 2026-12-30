"""Check a forward-closed set via independent disjoint bit-mask equations.
No search, no solver, no assumptions on the duration of the treatment protocol."""
from pathlib import Path
F=255
adj=(6,17,33,192,194,196,56,56)
def mask(x,c):
    return sum(1<<i for i,k in enumerate(x) if k==c)
def decode(x):return tuple(mask(x,c) for c in '0123')
def nbr(R):
    return sum(1<<i for i in range(8) if R&adj[i])
def advance(x,A):
    R,Y,G,H=x
    R1=(R|Y)&(F^A)
    Y1=G&nbr(R1)&(F^A)
    G1=(H|(G&~nbr(R1)))&(F^A)
    H1=A
    return R1,Y1,G1,H1
lines=Path('closed_states.txt').read_text().splitlines()
assert all(len(line)==8 and set(line)<=set('0123') for line in lines)
S=set(map(decode,lines))
assert len(lines)==len(S)==1757 and (F,0,0,0) in S
count=0
for x in S:
    R,Y,G,H=x
    assert R|Y  # no clear state is contained in this invariant
    for A in [0]+[1<<i for i in range(8)]:
        assert advance(x,A) in S
        count+=1
print('PASS: 1757-state forward-closed invariant; 15813 transitions, no terminal state.')
assert count==15813
