# Ed's independent recomputation for Quinnteger v2. Written from SPEC-QUINNTEGER-v2.md only; imports nothing from Neon's code.
import json, sys, itertools, collections, math
ROOT=sys.argv[1]
facts=[json.loads(l) for l in open(ROOT+'/facts/facts.jsonl')]
anch=json.load(open(ROOT+'/facts/anchors.json'))['subjects']
TY={'T0':2026,'T1':1958,'T2':1622}
QUOTA={'c1':6,'c2':10,'c3':8,'c4':8,'c5':8,'c6':8,'c7':6,'c8':6}
CATS=list(QUOTA)
W={'W1':{c:2 for c in CATS},'W2':dict(zip(CATS,[2,3,4,5,6,7,8,9])),'W3':dict(zip(CATS,[2,2,3,3,4,4,9,9]))}
SUBJ=['Quinn','Vulcano','Gatto','Murray']
qual=lambda f:f['status'] in('VERIFIED','SINGLE-SOURCE')
print('statuses:',dict(collections.Counter(f['status'] for f in facts)))
by={s:{c:sorted([f for f in facts if f['subject']==s and f['category']==c and qual(f)],key=lambda f:f['id']) for c in CATS} for s in SUBJ}
K={c:min(QUOTA[c],min(len(by[s][c]) for s in SUBJ)) for c in CATS}
arms={'U':{s:[f for c in CATS for f in by[s][c]] for s in SUBJ},
      'E':{s:[f for c in CATS for f in by[s][c][:K[c]]] for s in SUBJ}}
def inc(fs,I):
    if I=='I1':return fs
    if I=='I2':return [f for f in fs if f['status']=='VERIFIED']
    if I=='I3':return [f for f in fs if f['category']!='c7']
    if I=='I4':return [f for f in fs if f['category'] in CATS[:5]]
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
    if C=='C4':return sum(ks)**2
CELLS=['%s.%s.%s.%s'%x for x in itertools.product(['I1','I2','I3','I4'],W,['C1','C2','C3','C4'],['A1','A2','A3','A4'])]
res={}
for arm in 'UE':
    out={}
    for s,T,c in itertools.product(SUBJ,TY,CELLS):
        I,Wn,C,A=c.split('.')
        fs=inc(arms[arm][s],I); ks=[W[Wn][f['category']] for f in fs]; ids=[f['id'] for f in fs]
        Y=abs(TY[T]-anch[s][A]['year']); cb=comb(ks,ids,C) if fs else 0
        out[(s,T,c)]=(len(fs),cb,Y,cb*Y)
    theirs={}
    fn={'U':'multiverse.jsonl','E':'multiverse_equalized.jsonl'}[arm]
    for l in open(ROOT+'/results/'+fn):
        r=json.loads(l); theirs[(r['subject'],r['target'],r['cell'])]=(r['n'],int(r['combine']),r['Y'],int(r['Q_star']))
    mism=[k for k in out if out[k]!=theirs.get(k)]
    print(f'ARM {arm}: mine {len(out)} theirs {len(theirs)} keys equal {set(out)==set(theirs)} mismatches {len(mism)}',mism[:3])
    res[arm]=out
print('K per category (arm E):',K)
print('pool counts per subject (qualifying):',{s:sum(len(by[s][c]) for c in CATS) for s in SUBJ})
print('anchors:',{s:{a:anch[s][a]['year'] for a in ('A1','A2','A3','A4')} for s in SUBJ})
def stats(arm):
    o=res[arm]; first=collections.Counter(); weak=collections.Counter(); tie_all=0
    for c in CELLS:
        v={s:o[(s,'T0',c)][3] for s in SUBJ}; m=max(v.values()); nm=list(v.values()).count(m)
        for s in SUBJ:
            if v[s]==m:
                weak[s]+=1
                if nm==1:first[s]+=1
        if len(set(v.values()))==1:tie_all+=1
    return first,weak,tie_all
for arm in 'UE':
    f,w,t=stats(arm)
    print(f'ARM {arm} strict-first:',{s:f[s] for s in SUBJ},'weak-first:',{s:w[s] for s in SUBJ},'tie-all-four:',t,'/192 =',round(t/192,6))
    o=res[arm]; qs=[o[('Quinn','T0',c)][3] for c in CELLS if o[('Quinn','T0',c)][3]>0]
    print('   Quinn T0 span log10(max/min) over non-zero:',round(math.log10(max(qs)/min(qs)),6),'n nonzero',len(qs))
# placebo: statistic = strict-first share for "the subject in Quinn's slot"; 24 perms of labels
f,_,_=stats('U'); share={s:f[s]/192 for s in SUBJ}
vals=[]
for perm in itertools.permutations(SUBJ):
    vals.append(share[perm[0]])   # data placed in Quinn's slot (labels permuted)
obs=share['Quinn']; ge=sum(1 for v in vals if v>=obs)
print('ARM U placebo: distinct values in the 24 perms:',sorted(set(round(v,4) for v in vals),reverse=True),'| permutations >= observed:',ge,'-> smallest possible p =',6/24)
f,_,_=stats('E'); shareE={s:f[s]/192 for s in SUBJ}; obsE=shareE['Quinn']
print('ARM E placebo: >= observed:',sum(1 for p in itertools.permutations(SUBJ) if shareE[p[0]]>=obsE))
# selection rule in arm U
o=res['U']
marg={c:o[('Quinn','T0',c)][3]-max(o[(s,'T0',c)][3] for s in SUBJ[1:]) for c in CELLS}
best=max(marg[c] for c in CELLS)
cand=[c for c in CELLS if marg[c]==best]
pick=sorted(cand,key=lambda c:(-o[('Quinn','T0',c)][3],c))[0]
print('selection: max margin',best,'candidates',cand,'-> pick',pick,'Q*',o[('Quinn','T0',pick)][3])
print('margins >0 / ==0 / <0:',sum(1 for m in marg.values() if m>0),sum(1 for m in marg.values() if m==0),sum(1 for m in marg.values() if m<0))
vals_m=sorted(marg.values()); 
print('margin percentile at-or-above:',round(100*sum(1 for m in vals_m if m<=marg[pick])/192,2),' strictly-above:',round(100*sum(1 for m in vals_m if m<marg[pick])/192,2))
qq=[o[('Quinn','T0',c)][3] for c in CELLS]
print('Q* percentile of pick (descriptive): at-or-above',round(100*sum(1 for q in qq if q<=o[('Quinn','T0',pick)][3])/192,2),'strictly-above',round(100*sum(1 for q in qq if q<o[('Quinn','T0',pick)][3])/192,2))
print('counts in pick cell (n per subject):',{s:o[(s,'T0',pick)][0] for s in SUBJ},'| Q* shared by',sum(1 for s in SUBJ if o[(s,'T0',pick)][3]==o[('Quinn','T0',pick)][3]),'of 4')
