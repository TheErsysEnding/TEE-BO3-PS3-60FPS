import sys, pickle, collections; sys.path.insert(0,'@BO3@/build/wf2/shadow'); from sm import *
D_='@BO3@/build/wf2/shadow/'; rec=sys.argv[1]; m=M(rec); R=pickle.load(open(D_+rec+'_draws.pkl','rb')); O=[o for o in draws(m,(8,9)) if not isinstance(o,tuple) and o.prim]; assert len(O)==len(R)
cf=lambda o:np.frombuffer(o.C.astype('>u4').tobytes(),'>f4').reshape(512,4)
def kind(o):
    if skinned(o): return 'figure'
    c=cf(o); a='alpha ' if o.vp in(0x31ba12f0,0x31bd6690) else ''
    return a+('world' if (c[376:380]==np.eye(4,dtype=np.float32)).all() else 'model')
S=collections.defaultdict(lambda: collections.Counter())
for o,r in zip(O,R):
    k=kind(o); r['kind']=k; s='missing' if 'cnt' not in r else 'all culled' if r['cnt'][0]==r['cnt'][1] else 'outside/no sample' if r['cnt'][3]==0 else 'covered by others' if not r['own'] else 'owns texels'
    S[(r['map'],k)][s]+=1; S[(r['map'],k)][s+' tri']+=r['idx']//3
for k in sorted(S): print(k,dict(S[k]))
pickle.dump(R,open(D_+rec+'_draws.pkl','wb'))
