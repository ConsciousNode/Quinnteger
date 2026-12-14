import json,sys,re,hashlib,os,collections
R=sys.argv[1]
facts=[json.loads(l) for l in open(R+'/facts/facts.jsonl')]
snaps={}
for f in os.listdir(R+'/facts/snapshots'):
    t=open(R+'/facts/snapshots/'+f,'rb').read(); snaps[hashlib.sha256(t).hexdigest()]=(f,t.decode('utf8','replace'))
print('facts',len(facts),'| snapshot files',len(snaps),'| bytes',sum(len(v[1]) for v in snaps.values()))
print('status counts:',dict(collections.Counter((f['subject'],f['status']) for f in facts)))
# 1. snapshot hashes resolve
unres=[(f['id'],s['url']) for f in facts for s in f['sources'] if s['snapshot_sha256'] not in snaps]
print('sources whose snapshot hash matches no shipped snapshot file:',len(unres),unres[:3])
# 2. domains
dom=collections.Counter(s['domain'] for f in facts for s in f['sources']);print('domains:',dict(dom))
# 3. independent_sources / status consistency
bad=[f['id'] for f in facts if f['status']!='NOT RETRIEVED' and (len({s['domain'] for s in f['sources']})>=2)!=(f['status']=='VERIFIED')]
print('status inconsistent with distinct-domain count:',bad[:10],len(bad))
# 4. support check: every number/year/proper-noun-ish token in the statement appears in at least one cited snapshot
def toks(s):
    nums=set(re.findall(r'\d[\d,\.]*\d|\d',s))
    caps=set(w for w in re.findall(r"[A-Z][A-Za-z'’\-]{3,}",s))
    return nums,caps
unsupported=[]
for f in facts:
    if f['status']=='NOT RETRIEVED':continue
    text=' '.join(snaps[s['snapshot_sha256']][1] for s in f['sources'] if s['snapshot_sha256'] in snaps)
    nums,caps=toks(f['statement'])
    miss=[n for n in nums if n.replace(',','') not in text.replace(',','')]
    missc=[c for c in caps if c.lower() not in text.lower()]
    if miss or len(missc)>=2: unsupported.append((f['id'],f['subject'],f['statement'][:90],miss,missc))
print('facts with a number or >=2 names NOT found in their cited snapshots:',len(unsupported))
for u in unsupported[:40]: print(' ',u)
# 5. longest verbatim word run shared between statement and its snapshots (spec: <= 25)
def lcs_run(a,b):
    a=a.lower().split();b=b.lower().split();best=0
    idx=collections.defaultdict(list)
    for j,w in enumerate(b):idx[w].append(j)
    for i,w in enumerate(a):
        for j in idx[w]:
            k=0
            while i+k<len(a) and j+k<len(b) and a[i+k]==b[j+k]:k+=1
            best=max(best,k)
    return best
mx=max((lcs_run(f['statement'],snaps[s['snapshot_sha256']][1]),f['id']) for f in facts if f['status']!='NOT RETRIEVED' for s in f['sources'] if s['snapshot_sha256'] in snaps)
print('longest shared word run with any cited snapshot:',mx)
# 6. forbidden content scan
bad_words=r"\b(wife|husband|married|marriage|divorc\w*|daughter|son\b|children|kids|girlfriend|boyfriend|dating|health|cancer|illness|disease|injur\w*|surgery|arrest\w*|lawsuit|sued|court|net worth|salary|income|address|lives in|resid\w*|died|death|rehab|addict\w*|lazy|fail\w*|stupid|fired|scandal|rumou?r\w*)\b"
hits=[(f['id'],f['subject'],f['statement']) for f in facts if re.search(bad_words,f['statement'],re.I)]
print('statements matching the forbidden-topic word scan:',len(hits))
for h in hits: print(' ',h)
# 7. NOT RETRIEVED facts
for f in facts:
    if f['status']=='NOT RETRIEVED':print('NR:',f['id'],f['subject'],f['category'],'|',f['statement'][:100],'| sources',[s['url'] for s in f['sources']],'| hashes',[s['snapshot_sha256'][:8] for s in f['sources']])
# 8. quota/category counts
cc=collections.Counter((f['subject'],f['category']) for f in facts if f['status']!='NOT RETRIEVED')
print('per-subject totals (qualifying):',{s:sum(v for (ss,c),v in cc.items() if ss==s) for s in ['Quinn','Vulcano','Gatto','Murray']})
print('verified share per subject:',{s:sum(1 for f in facts if f['subject']==s and f['status']=='VERIFIED') for s in ['Quinn','Vulcano','Gatto','Murray']})
