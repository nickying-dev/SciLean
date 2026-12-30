"""Run with Python and NumPy from the unpacked SciLean statistics package.
Rebuild the post hoc analysis and audit pooled and per-run fixed-draft data.
"""
from pathlib import Path
import csv,io
import numpy as np
base=Path(__file__).resolve().parent
def read(sheet):
    with (base/(sheet+'.csv')).open(encoding='utf-8-sig',newline='') as stream:
        return list(csv.DictReader(stream))
def dump(name,rows):
    with (base/name).open("w",encoding="utf-8-sig",newline="") as f:
        out=csv.DictWriter(f,fieldnames=list(rows[0]))
        out.writeheader()
        out.writerows(rows)

sy=read("symbolic")
orig=[row for row in read("interactive") if row["cohort"]=="original"]
benchmark=read("symbolic_paired")
drafts=read("fixed_drafts")
ledger=read("fixed_all")
prior={r["id"]:int(r["prior"]) for r in orig}
blocks={r["id"]:int(r["block"]) for r in sy}
ob={r["id"]:int(r["block"]) for r in orig}
assert len(orig)==18000 and len(sy)==16000 and prior.keys()==blocks.keys()
assert len(blocks)==1000 and sum(prior.values())==401
assert all(int(r["prior"])==prior[r["id"]] and int(r["block"])==ob[r["id"]] for r in orig)
assert all(int(r["block"])==blocks[r["id"]] for r in sy)
assert len(set(blocks.values()))==len(set(ob.values()))==len({(blocks[t],ob[t]) for t in blocks})==63
arms=sorted({r["arm"] for r in sy})
runs=('1','2')
outcome={(r["id"],r["run"],r["arm"]):int(r["strict"]) for r in sy}
assert len(outcome)==16000
checks=[]
wins=[]
for label in ("all","excluding_prior"):
    targets=[t for t in blocks if label=="all" or prior[t]==0]
    groups=sorted({blocks[t] for t in targets})
    n=len(groups)
    assert (len(targets),n)==((1000,63) if label=="all" else (599,45))
    # Resample directories, retaining every target, approach and both runs together.
    m=np.zeros((n,len(arms)+1))
    for t in targets:
        j=groups.index(blocks[t])
        for run in runs:
            m[j,-1]+=1
            for a,arm in enumerate(arms):
                m[j,a]+=outcome[t,run,arm]
    rng=np.random.Generator(np.random.PCG64(20261218))
    samp=rng.multinomial(n,np.full(n,1/n),size=10000) @ m
    for name,left,right in (("MLP","A4","A5"),("GNN","A6","A7")):
        l,r=arms.index(left),arms.index(right)
        diff=m[:,r]-m[:,l]
        point=100*diff.sum()/m[:,-1].sum()
        lo,hi=np.quantile(100*(samp[:,r]-samp[:,l])/samp[:,-1],[.025,.975])
        if label=="all":
            old=next(q for q in benchmark if (q["left"],q["right"])==(left,right))
            np.testing.assert_allclose([point,lo,hi],[float(old[k]) for k in ["gain_pp","cluster_lower_pp","cluster_upper_pp"]],atol=1e-5,rtol=0)
        detail={}
        gain=set()
        for run in runs:
            deltas={t:outcome[t,run,right]-outcome[t,run,left] for t in targets}
            for t,x in deltas.items():
                if x!=0:
                    if x>0:gain.add(t)
                    if label=="all":wins.append(dict(encoder=name,run=run,target=t,prior=prior[t],directory=blocks[t],change=x))
            detail.update({"run"+run+"_off":sum(outcome[t,run,left] for t in targets),
                           "run"+run+"_on":sum(outcome[t,run,right] for t in targets),
                           "run"+run+"_wins":sum(x>0 for x in deltas.values()),
                           "run"+run+"_losses":sum(x<0 for x in deltas.values())})
        # Optional two-sided check under independent sign exchangeability by directory.
        # Here all nonzero directory differences are positive, so only two assignments
        # (all plus and all minus) attain the observed absolute sum among 2**q signs.
        q=int(np.count_nonzero(diff))
        assert q>0 and (diff>=0).all()
        checks.append(dict(subset=label,encoder=name,targets=len(targets),directories=n,**detail,
                           distinct_wins=len(gain),nonzero_directories=q,change_pp=point,
                           bootstrap_lower_pp=lo,bootstrap_upper_pp=hi,sign_flip_p=2/(2**q)))
        print(label,name,len(gain),point,lo,hi,2/(2**q))
dump("paired-coverage.csv",checks)
dump("changed-targets.csv",wins)
# Fixed drafts use original acceptance, not strict audit. Recompute token and proof totals.
dd={(r["model"],r["run"],r["id"]):(int(r["draft_success"]),int(r["draft_tokens"])) for r in drafts}
assert len(dd)==len(drafts)==4734
tokens=[]
for model in ("deepseek","goedel","qwen35"):
    for name,left,right in (("MLP","A4","A5"),("GNN","A6","A7")):
        costs=[]
        for arm in [left,right]:
            nsolved=ntokens=0
            for run in runs:
                ys=[(1,0) if int(r["original"]) else dd[model,run,r["id"]] for r in sy if r["run"]==run and r["arm"]==arm]
                assert len(ys)==1000
                count,total=map(sum,zip(*ys))
                record=next(r for r in ledger if (r["model"],r["run"],r["arm"])==(model,run,arm))
                assert (count,total)==(int(record["solved"]),int(record["logical_tokens"]))
                nsolved+=count
                ntokens+=total
            costs.append((nsolved,ntokens))
        (s0,c0),(s1,c1)=costs
        tokens.append(dict(model=model,encoder=name,solved_off=s0,solved_on=s1,tokens_off=c0,tokens_on=c1,
                           total_reduction_pct=100*(1-c1/c0),unit_reduction_pct=100*(1-(c1/s1)/(c0/s0))))
dump("fixed-draft-coverage.csv",tokens)

# Check all eight policies, including the four simpler reference procedures.
assert len(ledger)==48
for line in ledger:
    model,run,arm=(line[k] for k in ['model','run','arm'])
    entries=[(1,0) if int(r['original']) else dd[model,run,r['id']] for r in sy if r['run']==run and r['arm']==arm]
    assert len(entries)==1000
    assert tuple(map(sum,zip(*entries)))==(int(line['solved']),int(line['logical_tokens']))
print('Verified 48 run-level totals against 4,734 original-rule draft records.')
