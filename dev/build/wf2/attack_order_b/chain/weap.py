"""weap.py rec: rigid parts of the weapon (steps 11 and 14): how many triangles / corners the rules of the culling program would leave (outside, back side), for several limits of w"""
import sys; sys.path.insert(0,'@BO3@/build/wf2/attack_order_b/chain'); rec=sys.argv[1]
from surf import *; import ocnt as cnt; from tric import fifo, classes
m,L,eye=table(rec,'../sim/stat.json' if rec=='frame2' else '../sim/stat3.json'); T=collections.Counter()
for st in (11,14):
    for d in [d for d in L if d.step==st and d.k=='MODEL']:
        I=sm.indices(d).reshape(-1,3); U=np.unique(I); W=sm.world(d,U); C=sm.clip(d,W); w=C[:,3]; r=[]
        r0=classes(d); cull=(d.G.get(0x183c),d.G.get(0x1830),d.G.get(0x1834)); best=None
        for sg in (1,-1):
            cnt.SGN=sg; z=cnt.keep(d,near=4.0,marg=.25,add=.125); z1=cnt.keep(d,near=.2,marg=.25,add=.125); r.append((int(z[1].sum()),int(z1[1].sum()),int(z1[2].sum()),int(z1[3].sum())))
        cnt.SGN=-1; k=cnt.keep(d,near=4.0,marg=.25,add=.125)[1]; k1=cnt.keep(d,near=.2,marg=.25,add=.125)[1]
        v=int(fifo(I.reshape(-1))); a=int(fifo(I[k].reshape(-1))) if k.any() else 0; b=int(fifo(I[k1].reshape(-1))) if k1.any() else 0
        print(st,d.no,'tri',len(I),'corners',v,'state',[hex(x) if x is not None else None for x in cull],'w %.2f..%.2f'%(w.min(),w.max()),'left (sign +): near 4 / near .2',r[0][:2],'(sign -)',r[1][:2],'corners left',a,b,'px',getattr(d,'st',None) and '')
        T[st,'corners']+=v; T[st,'near 4']+=a; T[st,'near .2']+=b; T[st,'tri']+=len(I); T[st,'tri near 4']+=int(k.sum()); T[st,'tri near .2']+=int(k1.sum())
print(rec,{str(k):v for k,v in T.items()})
