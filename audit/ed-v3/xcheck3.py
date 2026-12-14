# Ed's independent recomputation for Quinnteger v3 (3 arms, scope, floors, coverage, anchor-token). From SPEC-QUINNTEGER-v3.md only.
import json,sys,itertools,collections,math,re,os,hashlib
ROOT=sys.argv[1]
facts=[json.loads(l) for l in open(ROOT+'/facts/facts.jsonl')]
anch=json.load(open(ROOT+'/facts/anchors.json'))['subjects']
mask=json.load(open(ROOT+'/config/mask.json'))['subject_tokens']
TY={'T0':2026,'T1':1958,'T2':1622}
QUOTA={'c1':6,'c2':10,'c3':8,'c4':8,'c5':8,'c6':8,'c7':6,'c8':6}; CATS=list(QUOTA)
W={'W1':{c:2 for c in CATS},'W2':dict(zip(CATS,[2,3,4,5,6,7,8,9])),'W3':dict(zip(CATS,[2,2,3,3,4,4,9,9]))}
SUBJ=['Quinn','Vulcano','Gatto','Murray']
qual=[f for f in facts if f['status'] in('VERIFIED','SINGLE-SOURCE')]
def m(st):
    for t in sorted(mask,key=len,reverse=True): st=st.replace(t,'[SUBJECT]')
    return st
who=collections.defaultdict(set)
for f in qual: who[m(f['statement'])].add(f['subject'])
for f in qual: f['_scope']='SHARED' if len(who[m(f['statement'])])>=2 else 'SPECIFIC'
print('qualifying',len(qual),'| per subject',{s:sum(1 for f in qual if f['subject']==s) for s in SUBJ})
print('SPECIFIC per subject',{s:sum(1 for f in qual if f['subject']==s and f['_scope']=='SPECIFIC') for s in SUBJ},'SHARED',{s:sum(1 for f in qual if f['subject']==s and f['_scope']=='SHARED') for s in SUBJ})
# floors
for s in SUBJ:
    tot=sum(1 for f in qual if f['subject']==s); sp=[f for f in qual if f['subject']==s and f['_scope']=='SPECIFIC']
    pc={c:sum(1 for f in sp if f['category']==c) for c in CATS}
    print(f'  floor {s}: total>=90 {tot>=90} | specific>=50 {len(sp)>=50} | min specific per category {min(pc.values())} {pc}')
# coverage + anchor rules (my own implementation)
snaps={}
for fn in os.listdir(ROOT+'/facts/snapshots'):
    t=open(ROOT+'/facts/snapshots/'+fn,'rb').read(); snaps[hashlib.sha256(t).hexdigest()]=t.decode('utf8','replace').lower()
stop=set('the a an of in on at for to and with as by from that was were his he is are who their it its this these those into over after before during across when while'.split())
names={w for t in mask for w in re.findall(r"[A-Za-z]+",t)}
lowcov=[];gen=[];nosnap=[]
for f in qual:
    try: text=' '.join(snaps[s['snapshot_sha256']] for s in f['sources'])
    except KeyError: nosnap.append(f['id']); continue
    ws=[w for w in re.findall(r"[a-z0-9][a-z0-9'’\-]*",f['statement'].lower()) if w not in stop and len(w)>2]
    c=sum(1 for w in ws if w in text)/len(ws) if ws else 1.0
    f['_cov']=c
    if c<0.6: lowcov.append((f['id'],round(c,2)))
    caps=[w for w in re.findall(r"\b[A-Z][A-Za-z'’\-]*",f['statement']) if w not in names]
    if not(re.search(r'\d',f['statement']) or caps): gen.append(f['id'])
print('facts with unresolved snapshot hash:',nosnap[:5],len(nosnap),'| coverage<0.60:',len(lowcov),lowcov[:8],'| GENERIC:',len(gen),gen[:5])
cv=sorted(f['_cov'] for f in qual if '_cov' in f); print('coverage min',round(cv[0],3),'p10',round(cv[len(cv)//10],3),'median',round(cv[len(cv)//2],3))
# arms
def bycat(s,pred): return {c:sorted([f for f in qual if f['subject']==s and f['category']==c and pred(f)],key=lambda f:f['id']) for c in CATS}
pool={'U':{s:bycat(s,lambda f:True) for s in SUBJ},'S':{s:bycat(s,lambda f:f['_scope']=='SPECIFIC') for s in SUBJ}}
K={c:min(QUOTA[c],min(len(pool['U'][s][c]) for s in SUBJ)) for c in CATS}
arms={'U':{s:[f for c in CATS for f in pool['U'][s][c]] for s in SUBJ},'S':{s:[f for c in CATS for f in pool['S'][s][c]] for s in SUBJ},
      'E':{s:[f for c in CATS for f in pool['U'][s][c][:K[c]]] for s in SUBJ}}
print('K arm E',K)
def inc(fs,I):
    return {'I1':fs,'I2':[f for f in fs if f['status']=='VERIFIED'],'I3':[f for f in fs if f['category']!='c7'],'I4':[f for f in fs if f['category'] in CATS[:5]]}[I]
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
CELLS=['%s.%s.%s.%s'%x for x in itertools.product(['I1','I2','I3','I4'],W,['C1','C2','C3','C4'],['A1','A2','A3','A4'])]
res={}
for arm,fn in (('U','multiverse.jsonl'),('S','multiverse_specific.jsonl'),('E','multiverse_equalized.jsonl')):
    out={}
    for s,T,c in itertools.product(SUBJ,TY,CELLS):
        I,Wn,C,A=c.split('.'); fs=inc(arms[arm][s],I)
        ks=[W[Wn][f['category']] for f in fs]; Y=abs(TY[T]-anch[s][A]['year']); cb=comb(ks,[f['id'] for f in fs],C) if fs else 0
        out[(s,T,c)]=(len(fs),cb,Y,cb*Y)
    th={}
    for l in open(ROOT+'/results/'+fn):
        r=json.loads(l); th[(r['subject'],r['target'],r['cell'])]=(r['n'],int(r['combine']),r['Y'],int(r['Q_star']))
    mm=[k for k in out if out[k]!=th.get(k)]
    print(f'ARM {arm}: {len(out)} values, keys equal {set(out)==set(th)}, mismatches {len(mm)} {mm[:2]}'); res[arm]=out
def stats(arm):
    o=res[arm]; first=collections.Counter(); weak=collections.Counter(); tie=0
    for c in CELLS:
        v={s:o[(s,'T0',c)][3] for s in SUBJ}; mx=max(v.values()); k=list(v.values()).count(mx)
        for s in SUBJ:
            if v[s]==mx:
                weak[s]+=1
                if k==1:first[s]+=1
        tie+= len(set(v.values()))==1
    return first,weak,tie
for arm in 'USE':
    f,w,t=stats(arm); o=res[arm]
    qs=[o[('Quinn','T0',c)][3] for c in CELLS if o[('Quinn','T0',c)][3]>0]
    print(f'ARM {arm} strict-first',{s:f[s] for s in SUBJ},'| Quinn weak',w['Quinn'],'| tie-all',t,round(t/192,6),'| Quinn span',round(math.log10(max(qs)/min(qs)),6))
o=res['U']; marg={c:o[('Quinn','T0',c)][3]-max(o[(s,'T0',c)][3] for s in SUBJ[1:]) for c in CELLS}
best=max(marg.values()); cand=[c for c in CELLS if marg[c]==best]; pick=sorted(cand,key=lambda c:(-o[('Quinn','T0',c)][3],c))[0]
print('selection pick',pick,'margin',best,'| positive/zero/negative margins',sum(1 for x in marg.values() if x>0),sum(1 for x in marg.values() if x==0),sum(1 for x in marg.values() if x<0))
print('margin pct at-or-above',round(100*sum(1 for x in marg.values() if x<=marg[pick])/192,2),'strictly-above',round(100*sum(1 for x in marg.values() if x<marg[pick])/192,2))
qq=[o[('Quinn','T0',c)][3] for c in CELLS]; q=o[('Quinn','T0',pick)][3]
print('Q* of pick',q,'pct at-or-above',round(100*sum(1 for x in qq if x<=q)/192,2),'| n per subject in pick',{s:o[(s,'T0',pick)][0] for s in SUBJ},'| shared by',sum(1 for s in SUBJ if o[(s,'T0',pick)][3]==q))
# which Murray cells: counts vs anchors
fU,_,_=stats('U'); lead=collections.Counter()
for c in CELLS:
    v={s:o[(s,'T0',c)][3] for s in SUBJ}
    if max(v.values())==v['Murray'] and list(v.values()).count(v['Murray'])==1: lead[c.split('.')[3]]+=1
print('Murray strict-first in arm U by anchor:',dict(lead),'(48 cells per anchor)')
# placebo distinct values
sh={s:fU[s]/192 for s in SUBJ}; print('placebo distinct values arm U',sorted({round(sh[p[0]],6) for p in itertools.permutations(SUBJ)},reverse=True))
