# Ed's own resampling replica for M19b condition (c). Same design as the spec (arm U: each fact kept with p=0.8), own RNG, own seed;
# it cannot reproduce Neon's exact draws, only the distribution.
import json,sys,random,itertools,collections
ROOT=sys.argv[1]; SEED=int(sys.argv[2]) if len(sys.argv)>2 else 7
facts=[json.loads(l) for l in open(ROOT+'/facts/facts.jsonl')]
anch=json.load(open(ROOT+'/facts/anchors.json'))['subjects']
CATS=['c1','c2','c3','c4','c5','c6','c7','c8']
W={'W1':[2]*8,'W2':[2,3,4,5,6,7,8,9],'W3':[2,2,3,3,4,4,9,9]}
SUBJ=['Quinn','Vulcano','Gatto','Murray']
pool={s:[f for f in facts if f['subject']==s and f['status'] in('VERIFIED','SINGLE-SOURCE')] for s in SUBJ}
ci={c:i for i,c in enumerate(CATS)}
def comb(ks,ids,C):
    n=len(ks)
    if C=='C1':
        p=1
        for k in ks:p*=k
        return p
    if C=='C2':return sum(ks)*n
    if C=='C3':
        p=1
        for k,_ in sorted(zip(ks,ids),key=lambda t:(-t[0],t[1]))[:7]:p*=k
        return p
    return sum(ks)**2
def incl(fs,I):
    if I=='I1':return fs
    if I=='I2':return [f for f in fs if f['status']=='VERIFIED']
    if I=='I3':return [f for f in fs if f['category']!='c7']
    return [f for f in fs if f['category'] in CATS[:5]]
CELLS=list(itertools.product(['I1','I2','I3','I4'],W,['C1','C2','C3','C4'],['A1','A2','A3','A4']))
rng=random.Random(SEED); P=[]
for d in range(1000):
    kept={s:[f for f in pool[s] if rng.random()<0.8] for s in SUBJ}
    first=0
    for I,Wn,C,A in CELLS:
        q={}
        for s in SUBJ:
            fs=incl(kept[s],I)
            ks=[W[Wn][ci[f['category']]] for f in fs]
            q[s]=(comb(ks,[f['id'] for f in fs],C) if fs else 0)*abs(2026-anch[s][A]['year'])
        m=max(q.values())
        if q['Quinn']==m and list(q.values()).count(m)==1:first+=1
    P.append(first/192)
P.sort()
above=sum(1 for p in P if p>0.25)
print('arm U replica: mean',round(sum(P)/1000,4),'median',P[499],'p05',P[49],'p95',P[949],'share of draws with P(Quinn strict)>0.25:',above/1000)
