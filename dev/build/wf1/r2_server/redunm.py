"""redunm.py snap: the main thread's picture twice; calls of the second picture with exactly the same inputs as a call in the first one (memory of results from picture to picture)"""
import sys, os; os.environ['PPCDEV']='@BO3@/build/wf1/r2_server/ppc'; sys.path.insert(0,'@BO3@/build/wf1/r2_server'); import sv, collections, numpy as np
from redun import T, MS
snap=sys.argv[1]; m=sv.mk(snap,who='main'); m.costs('game'); m.option('mode',2); m.option('coldcache'); m.option('rminn',60); RR=[]
for i in range(3):
    m.option('redun',1); r=m.call(0x1e4de4,limit=10**8,check=False); m.option('redun',0); R=np.frombuffer(m.redun(),T); print('picture',i,r.n,'%.3f ms'%(r.cyc/MS),m.where(r)[:100],len(R)); 
    x=m.r32(0xe04b90)+0x2f4c; m.w32(x,m.r32(x)+20); np.save('@BO3@/build/wf1/r2_server/redm%d_%s.npy'%(i,snap),R)
