"""Replay the six optimal plays in Domino.tex. Python 3, with assertions enabled."""
from itertools import combinations_with_replacement

plays = [
    (490, "A14 X11 A44 B12 B26 B66 C15 C55 D01 D00 D02 D25 D05 D03 D35 D45 D04 A34 D06 A23 D16 D13 D33 D36 A22 D46 A24 B56"),
    (490, "A23 X22 A36 B24 B44 A66 C25 C55 D02 D00 D03 D35 D05 D04 D45 B34 B33 D15 D11 D12 D26 C56 C06 C01 C14 C46 B13 B16"),
    (485, "X11 A13 B12 B26 B66 C15 C55 D01 D06 A23 A22 D46 A24 A04 D44 A00 A02 A25 A05 A03 A35 A45 C56 D34 D33 A14 A16 D36"),
    (485, "X22 A23 A36 B24 B44 A66 C25 C55 D02 D00 D03 D35 D05 D04 D45 B34 B33 D15 D11 D12 D26 C56 C06 C01 C14 C46 B13 B16"),
    (485, "X33 A13 A14 B36 A44 B66 C35 C55 D03 D00 D01 D15 D05 D02 D25 D45 D04 A34 D06 A23 D16 D11 A26 D12 D22 A46 D24 B56"),
    (200, "A23 A22 B33 A24 B13 B14 A46 A16 A11 B44 A12 A26 A66 B34 B03 B06 B36 B35 A56 A55 B05 B00 B01 B15 B25 B02 B04 B45"),
]

def verify(text):
    spinner = None
    arms = {}
    total = 0
    unused = set(combinations_with_replacement(range(7),2))
    steps = text.split()
    for j,token in enumerate(steps):
        arm = token[0]
        x,y = map(int,token[1:])
        unused.remove((x,y))
        if arm=="X":
            assert x==y and spinner is None and j in (0,1)
            if j==1:
                assert steps[0][1]==str(x)
            spinner=x
        elif j==0:
            assert arm=="A" and x<y
            if "X" in text:
                arms["A"]=(y,False)
                total=x+y if (x+y)%5==0 else 0
                continue
            arms["A"]=(x,False)
            arms["B"]=(y,False)
        else:
            if arm not in arms:
                assert spinner is not None and arm=="ABCD"[len(arms)]
                old=spinner
            else:
                old=arms[arm][0]
            assert old in (x,y)
            arms[arm]=(x+y-old,x==y)
        value=sum(face*(2 if double else 1) for face,double in arms.values())
        if spinner is not None and len(arms)<2:
            value+=2*spinner
        if value%5==0:
            total+=value
    assert not unused
    return total

if __name__=='__main__':
    if not __debug__:
        raise RuntimeError("Switch on assertions.")
    for expected,text in plays:
        result=verify(text)
        assert result==expected
        print(text.split()[0],result)

