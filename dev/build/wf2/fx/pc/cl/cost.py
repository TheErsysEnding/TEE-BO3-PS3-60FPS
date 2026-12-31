"""cost.py: price of the clouds of the recorded pictures with the cost model of the interpreter (us at 3.2 GHz); first cloud with cold caches"""
import sys; sys.argv=['x','0']; sys.path[:0]=['@BO3@/build/wf2/fx/pc/cl']
from t_cloud import *
live(); R={}
for f in ('frame1','frame2','frame3'):
    mm=Mem().cmd('@BO3@/logs/snap/%s/frame.cmd'%f); D_=[d for d in frame(mm,consts=True,allstate=True) if d.vp==0x3301cab0]; R[f]=[quads(mm,d)[0] for d in D_]
setup(R['frame2'][0]); call()
for model in ('game','alone'):
    m.costs(model)
    for f,Cs in R.items():
        m.option('mode',2); m.option('coldcache'); o=[]
        for C in Cs: setup(C); o.append(call())
        print(model,f,'us per cloud',[round(r.cyc/3200,2) for r in o],'sum %.1f us'%(sum(r.cyc for r in o)/3200),'instructions',o[-1].n)
    m.clearprofile(); setup(R['frame2'][1]); call(); p=m.profile(); p.show(3,'why'); p.show(16,'block'); m.option('mode',0)
