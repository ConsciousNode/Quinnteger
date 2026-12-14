# Ed's independent recomputation. Written from SPEC-QUINNTEGER.md only; does not import or read any Neon code.
import json, sys, itertools, collections
ROOT=sys.argv[1]
facts=[json.loads(l) for l in open(ROOT+'/facts/facts.jsonl')]
anch=json.load(open(ROOT+'/facts/anchors.json'))
TY={'T0':2026,'T1':1958,'T2':1622}            # from the spec, M3
QUOTA={'c1':6,'c2':10,'c3':8,'c4':8,'c5':8,'c6':8,'c7':6,'c8':6}
W={'W1':{c:2 for c in QUOTA},'W2':dict(zip(['c1','c2','c3','c4','c5','c6','c7','c8'],[2,3,4,5,6,7,8,9])),
   'W3':dict(zip(['c1','c2','c3','c4','c5','c6','c7','c8'],[2,2,3,3,4,4,9,9]))}
SUBJ=['Quinn','Vulcano','Gatto','Murray']
qual=lambda f:f['status'] in('VERIFIED','SINGLE-SOURCE')
by={s:{c:sorted([f for f in facts if f['subject']==s and f['category']==c and qual(f)],key=lambda f:f['id']) for c in QUOTA} for s in SUBJ}
K={c:min(QUOTA[c],min(len(by[s][c]) for s in SUBJ)) for c in QUOTA}
eq={s:[f for c in QUOTA for f in by[s][c][:K[c]]] for s in SUBJ}
def inc(fs,I):
    if I=='I1':return fs
    if I=='I2':return [f for f in fs if f['status']=='VERIFIED']
    if I=='I3':return [f for f in fs if f['category']!='c7']
    if I=='I4':return [f for f in fs if f['category'] in('c1','c2','c3','c4','c5')]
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
out={}
for s,T,I,Wn,C,A in itertools.product(SUBJ,TY,['I1','I2','I3','I4'],W,['C1','C2','C3','C4'],['A1','A2','A3','A4']):
    fs=inc(eq[s],I); ks=[W[Wn][f['category']] for f in fs]; ids=[f['id'] for f in fs]
    Y=abs(TY[T]-anch[s][A]['year'])
    cb=comb(ks,ids,C) if fs else 0
    q=cb*Y
    out[(s,T,'%s.%s.%s.%s'%(I,Wn,C,A))]=(len(fs),cb,Y,q)
mine=out
theirs={}
for l in open(ROOT+'/results/multiverse.jsonl'):
    r=json.loads(l); theirs[(r['subject'],r['target'],r['cell'])]=(r['n'],int(r['combine']),r['Y'],int(r['Q_star']))
print('cells mine',len(mine),'theirs',len(theirs),'| key sets equal:',set(mine)==set(theirs))
mism=[k for k in mine if mine[k]!=theirs.get(k)]
print('mismatches (n, combine, Y, Q*):',len(mism)); print(mism[:5])
print('K per category:',K)
print('anchors:',{s:{a:anch[s][a]['year'] for a in ('A1','A2','A3','A4')} for s in SUBJ})
# my own specificity numbers at T0
cells=sorted({k[2] for k in mine if k[1]=='T0'})
first=collections.Counter();tie=collections.Counter();lead=0;tied_all=0
for c in cells:
    v={s:mine[(s,'T0',c)][3] for s in SUBJ};m=max(v.values())
    for s in SUBJ:
        if v[s]==m:
            tie[s]+=1
            if list(v.values()).count(m)==1:first[s]+=1
    if len(set(v.values()))==1:tied_all+=1
print('strictly first:',dict(first),' first-or-tied:',dict(tie),' all four identical in',tied_all,'of',len(cells),'cells')
# which axes ever separate subjects?
import itertools as it
sep=collections.Counter()
for c in cells:
    v={s:mine[(s,'T0',c)][3] for s in SUBJ}
    if len(set(v.values()))>1:
        I,Wn,Cn,A=c.split('.');sep[('I='+I)]+=1;sep['A='+A]+=1
print('cells where subjects differ, by axis value:',dict(sep))
# Quinn's Q* range at T0 and selected cell
qs=[mine[('Quinn','T0',c)][3] for c in cells]
import math
print('Quinn T0 min',min(qs),'max digits',len(str(max(qs))),'log10 span',round(math.log10(max(qs)/min(qs)),6))
margins={c:mine[('Quinn','T0',c)][3]-max(mine[(s,'T0',c)][3] for s in SUBJ if s!='Quinn') for c in cells}
best=max(margins.values());print('max margin',best,'first cell with it',min(c for c in cells if margins[c]==best),'| cells with margin>0:',sum(1 for m in margins.values() if m>0),'==0:',sum(1 for m in margins.values() if m==0),'<0:',sum(1 for m in margins.values() if m<0))
