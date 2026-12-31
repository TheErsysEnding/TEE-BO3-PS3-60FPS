"""cost.py: price of the clouds of the recorded pictures with the cost model of the interpreter (us at 3.2 GHz), first cloud of a picture with a cold cache, the others warm"""
import sys; sys.argv=['x','0']; sys.path[:0]=['@BO3@/build/wf2/fx/pc/cl']
from t_cloud import *
for model in ('game','alone'):
    m.costs(model)
    for f in ('frame1','frame2','frame3'):
        mm=Mem().cmd('@BO3@/logs/snap/%s/frame.cmd'%f); D_=[d for d in frame(mm,consts=True,allstate=True) if d.vp==0x3301cab0]; raw=mm.b(0x30000000+((D_[0].off[0]&0x7fffffff)),12288); m.write(PEA,raw); L=[]
        m.option('mode',2); m.option('coldcache')
        for d in D_: C,_,_,_=quads(mm,d); setup(C,FE[0]); L.append(call())
        m.option('mode',0); m.w32(CLW+4,0); print(model,f,'clouds',len(L),'us each',[round(r.cyc/3200,2) for r in L],'sum %.1f us'%(sum(r.cyc for r in L)/3200),'instructions',sum(r.n for r in L))
    m.option('mode',2); m.clearprofile(); setup(C,FE[0]); m.call(AT,CS,CS+160,AR,regs={'r29':SS,'r30':0,'r31':CS}); p=m.profile(); p.show(14,'why'); p.show(12,'block') if model=='alone' else None; m.option('mode',0)
