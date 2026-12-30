"""Regenerate the paper's principal estimates and paired intervals from minimal records."""
from pathlib import Path
import csv, json, hashlib, gzip, collections
import numpy as np

root = Path(__file__).resolve().parent
models = ['deepseek', 'goedel', 'qwen35']
def read(name):
    with (root/(name+'.csv')).open(encoding='utf-8-sig', newline='') as fp:
        return list(csv.DictReader(fp))
def check(values, expected, tol=1e-7):
    np.testing.assert_allclose(np.array(values, float), np.array(expected, float),
                               atol=tol, rtol=1e-10)
def draws(matrix, seed):
    """Each row contains all costs and outcomes for one paper/directory."""
    n = len(matrix)
    rng = np.random.Generator(np.random.PCG64(seed))
    w = rng.multinomial(n, np.full(n, 1/n), size=10000)
    return w @ matrix
def digest(v):
    data = json.dumps(v, sort_keys=True, separators=(',',':')).encode()
    return hashlib.sha256(data).hexdigest()
def structure(gg):
    c=collections.Counter()
    for g,m,Q,rows in gg:
        c['n']+=1;c['nonempty']+=bool(rows);c['pairs']+=len(rows);c['pos']+=sum(a[-2] for a in rows)
        freq=collections.Counter(x for a in rows for x in a[-1] if x in Q)
        c['shared']+=any(v>=2 for v in freq.values())
        c['shared_nonuniv']+=any(2<=v<len(rows) for v in freq.values())
        for tag,cand in [('any',rows),('cited',[a for a in rows if a[-2]])]:
            if len(cand)<2: continue
            c[tag+'two']+=1
            fs={frozenset(a[-1]).intersection(Q) for a in cand}
            eq=len([x for x in cand if set(x[-1])&set(Q)])>len([x for x in fs if x])
            seq=sorted(fs,key=len)
            inc=any(not a.issubset(b) for a,b in zip(seq,seq[1:]))
            c[tag+'equal']+=eq;c[tag+'incomp']+=inc;c[tag+'both']+=eq and inc
    return dict(c)

# Structure in the development corpus. Each constant identifier is local to a graph.
with gzip.open(root/'graphs.jsonl.gz','rt',encoding='utf8') as f:
    gg = [json.loads(x) for x in f]
for line in read('development'):
    split = line.pop('split')
    subset = [g for g in gg if split=='all' or (g[0]>=11)==(split=='fit')]
    assert structure(subset)=={k:int(v) for k,v in line.items()}
print('Development graphs:', len(gg))

# Repeated selector fits: resample directory blocks jointly over all eight arms.
sy = read('symbolic')
assert len(sy)==len({(i['id'],i['run'],i['arm']) for i in sy})==16000
arms = sorted({x['arm'] for x in sy})
m = np.zeros((63,9))
for x in sy:
    u = int(x['block'])
    m[u,arms.index(x['arm'])] += int(x['strict'])
    m[u,-1] += x['arm']=='A0'
for x in read('symbolic_summary'):
    items = [q for q in sy if q['run']==x['run'] and q['arm']==x['arm']]
    check([sum(int(q[k]) for q in items) for k in ('original','strict')],[x['legacy'],x['strict']])
boot = draws(m,20261218)
for x in read('symbolic_paired'):
    i,j = (arms.index(x[k]) for k in ('left','right'))
    a = (boot[:,j]-boot[:,i])*100/boot[:,-1]
    pt = (m[:,j]-m[:,i]).sum()*100/m[:,-1].sum()
    check([pt,*np.quantile(a,[.025,.975])],
          [x['gain_pp'],x['cluster_lower_pp'],x['cluster_upper_pp']],1e-5)
print('Audited symbolic proofs per run:', dict(zip(arms,m.sum(0)[:-1]/2)))

# Fixed drafts: credit a legacy tactic proof first, then charge the common draft.
drafts = read('fixed_drafts')
dd = {(x['model'],x['run'],x['id']): (int(x['draft_success']),int(x['draft_tokens'])) for x in drafts}
assert len(dd)==len(drafts)==4734
for x in read('fixed_summary'):
    totals = []
    for a in ['A0','A7']:
        arr = [(1,0,0) if int(q['original']) else (*dd[x['model'],q['run'],q['id']],1)
               for q in sy if q['arm']==a and x['run'] in ['pooled',q['run']]]
        assert len(arr)==int(x['N'])
        totals.append(np.sum(arr,axis=0))
    (n,t,c),(s,u,e) = totals
    check([n,s,t,u,c-e,100*(s-n)/int(x['N']),100*(1-u/t),100*(1-(u/s)/(t/n))],
          [x[k] for k in ('A0','A7','T0','T7','skipped','gain','save','unit')])
    if x['run']=='pooled':
        print(x['model'],'fixed drafts: skipped',c-e,'total reduction %.3f%%, unit reduction %.3f%%' %
              (100*(1-u/t),100*(1-(u/s)/(t/n))))

# Each statement appears in two rounds under all three policies.
raw = read('interactive')
key = lambda x: (x['cohort'],x['model'],x['id'],x['run'],x['arm'])
assert len(raw)==len(set(map(key,raw)))==27000
refs = {(x['cohort'],x['model'],x['metric']):[x[k] for k in ['estimate','low','high']]
        for x in read('contrasts')}
armref = {(x['cohort'],x['model'],x['arm']):[x[k] for k in
          ('solve_pct','tokens_per_target','tokens_per_success','wall_per_success')]
          for x in read('interactive_summary')}
for top in read('macro'):
    co = top['cohort']
    means = []
    for model in models:
        group = [x for x in raw if x['cohort']==co and x['model']==model]
        expected_n = 1000 if co=='original' else 500
        ids = {x['id'] for x in group}
        assert len(ids)==expected_n
        assert set(map(key,group))=={(co,model,t,r,a) for t in ids for r in '12' for a in 'BHS'}
        assert len({(x['id'],x['block'],x['prior']) for x in group})==expected_n
        for subset in (['all','exclude_direct'] if co=='original' else ['all']):
            data = [x for x in group if subset=='all' or x['prior']=='0']
            ids = sorted({x['id'] for x in data})
            assert len(ids)==(expected_n if subset=='all' else 599)
            blocks = sorted({int(x['block']) for x in data})
            ix = {b:i for i,b in enumerate(blocks)}
            # Columns: total trials, then triples of success, tokens, seconds by arm.
            mat = np.zeros((len(blocks),10))
            for x in data:
                a = 'BHS'.index(x['arm'])
                v = mat[ix[int(x['block'])]]
                v[0] += a==0
                v[1+3*a:4+3*a] += [int(x['success']),int(x['tokens_in'])+int(x['tokens_out']),float(x['wall'])]
            pop = 'all' if subset=='all' else 'all-'+digest(ids)
            seed = int(digest([41027,model,co,pop])[:16],16)
            boot = draws(mat,seed)
            total = mat.sum(0)
            def effects(t):
                n,b,bt,bw,h,ht,hw,s,st,sw = t.T
                return dict(solve_pp=100*(s-h)/n, tokens_per_target=st/ht,
                            tokens_per_success=(st/s)/(ht/h),wall_per_success=(sw/s)/(hw/h))
            pt,rep = effects(total),effects(boot)
            for metric in pt:
                if subset!='all' and metric!='solve_pp':
                    continue
                target = co if subset=='all' else 'original_599'
                check([pt[metric],*np.quantile(rep[metric],[.025,.975])],refs[target,model,metric])
            if subset=='all':
                for a,arm in enumerate('BHS'):
                    s,t,w = total[1+3*a:4+3*a]
                    check([100*s/total[0],t/total[0],t/s,w/s],armref[co,model,arm])
                means.append([*(100*total[1::3]/total[0]),pt['solve_pp'],
                              *(100*(1-pt[k]) for k in ('tokens_per_target','tokens_per_success','wall_per_success'))])
    macro = np.mean(means,axis=0)
    check(macro,[top[k] for k in ['B','H','S','delta','tokens_per_target','tokens_per_success','wall_per_success']])
    print(co,'B H S, difference (pp), three savings (%):', np.round(macro,2))

# Check all three per-draft summaries and the macro reduction mechanism.
for line in read('draft_counts'):
    for arm in ('H','S'):
        entries = [x for x in raw if x['model']==line['model'] and x['cohort']==line['cohort'] and x['arm']==arm]
        n = sum(int(x['drafts']) for x in entries)
        check([n, sum(int(x['tokens_in']) for x in entries)/n, sum(int(x['tokens_out']) for x in entries)/n],
              [line[arm+k] for k in ('_drafts','_input','_output')])
for x in read('by_model'):
    co,model=x['cohort'],x['model']
    check([armref[co,model,a][0] for a in 'BHS'],[x[a] for a in 'BHS'])
    check([100*(1-float(refs[co,model,k][0])) for k in ('tokens_per_target','tokens_per_success','wall_per_success')],
          [x[k] for k in ('tokens_per_target','tokens_per_success','wall_per_success')])
for x in read('fixed_all'):
    arr = [(1,0) if q['original']=='1' else dd[x['model'],q['run'],q['id']]
           for q in sy if q['run']==x['run'] and q['arm']==x['arm']]
    check(np.sum(arr,axis=0),[x['solved'],x['logical_tokens']])

print('All statistical checks passed. NumPy',np.__version__)
