import sys, collections; sys.path.insert(0,'@BO3@/build/wf2/attack_order_b/chain'); from seq12 import *
m,O=load(sys.argv[1]); L=[d for d in O if isinstance(d,D)]; e=[d for d in L if d.step==12][0]; eye=-f32(e.C[379])[:3]
R=collections.defaultdict(list); K=collections.defaultdict(list)
for d in L:
    k=kind(d,eye)
    for v,n in d.rep: R[(d.step,k)].append((v>>4)&0xfffff)
    if d.cond is not None: K[(d.step,k)].append((d.cond>>4)&0xfffff)
for n,X in (('report',R),('cond',K)):
    for k,v in sorted(X.items()): print(n,k,len(v),'different',len(set(v)),'%x..%x'%(min(v),max(v)),'sorted',v==sorted(v),[ '%x'%x for x in v[:12]])
a=set(R[(12,'BSP')]); b=set(R[(12,'SMOD')]); print('both',len(a&b))
