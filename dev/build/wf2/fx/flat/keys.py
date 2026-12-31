"""keys.py: how many different programs would there be if every material had its own (template, its numbers, its one-colour pictures)?"""
import os; os.environ.setdefault('OPENBLAS_NUM_THREADS','1')
import sys,struct,collections,pickle; sys.argv=['x']; sys.path[:0]=['@BO3@/build/wf2/fpload','@BO3@/src']; sys.stdout.reconfigure(encoding='utf8',errors='replace')
from dump import *
S=Snap('r20c'); u=S.u32; M,IM=pickle.load(open('mats3.pkl','rb')); _,TC=pickle.load(open('mats.pkl','rb')); PO={x['pool']:x for x in assets(S)}
def tech(t):
    if t in TC: return TC[t]
    w=[int(x) for x in S.words(t,12)]; b=S.rd(t+20,8); cnt=sum(b[:4]); L=[]
    for k in range(cnt): a=S.rd(w[11]+8*k,8) if S.ok(w[11],8*cnt) else bytes(8); L.append((a[0],a[1],a[2]<<8|a[3],a[4:]))
    TC[t]=(w[4],w[3],L,w[0]); return TC[t]
TY=collections.defaultdict(collections.Counter); KEYS=collections.defaultdict(set); SZ={}; types=collections.Counter(); tn=collections.defaultdict(collections.Counter)
for m in M:
    T=dict(m['T']); K={h:v for h,(n,v,a) in m['K'].items()}
    for ty,t in m['tech'].items():
        ps,vs,L,nm=tech(t)
        if ps not in PO: continue
        x=PO[ps]; types[ty]+=1; name=x['name'].split('#')[0]; tn[ty][name]+=1
        cv=tuple((d,K.get(a.hex())) for tp,st,d,a in L if st==1 and tp==1); fl=tuple((d,IM[T[a.hex()]]) for tp,st,d,a in L if st==1 and tp==2 and a.hex() in T and IM[T[a.hex()]] and IM[T[a.hex()]][0]=='$')
        KEYS[ty].add((ps,cv,fl)); m.setdefault('key',{})[ty]=(ps,cv,fl)
print(len(M)); allk=set()
for ty in sorted(types): 
    k=KEYS[ty]; allk|=k; print('type %2d: %4d materials %4d templates %4d different programs, %4d with one-colour pictures  %s'%(ty,types[ty],len({q[0] for q in k}),len(k),sum(1 for q in k if q[2]),tn[ty].most_common(3)))
print(len(allk),'all together')
pickle.dump((M,IM,TC),open('mats4.pkl','wb'))
