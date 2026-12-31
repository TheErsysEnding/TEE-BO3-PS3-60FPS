"""why.py snap [n]: causes of the main thread's time in the cost model, picture by picture (the first picture starts with cold caches)"""
import sys, os; os.environ['PPCDEV']='@BO3@/build/wf1/r2_server/ppc'; sys.path.insert(0,'@BO3@/build/wf1/r2_server'); import sv, collections, numpy as np
snap=sys.argv[1]; npic=int(sys.argv[2]) if len(sys.argv)>2 else 2; MS=3192e3
names=['issue','latency','load','unit','jump','wrong','text','L2','memory','page','LHS','TLB','sync','agen','compare']
m=sv.mk(snap,who='main'); m.costs('game'); m.option('mode',2); m.option('coldcache')
for i in range(npic):
    r=m.call(0x1e4de4,limit=10**8,check=False); p=m.profile(); A=p.A; w=A['w'].sum(0); c=A['c'].sum()
    print('picture',i,r.n,'%.3f ms'%(r.cyc/MS),m.where(r)[:60]); print('   ',' '.join('%s %.3f'%(k,v/MS) for k,v in sorted(zip(names,w),key=lambda z:-z[1])))
    e=A['e'].sum(0) if 'e' in A.dtype.names else None; print('   ',A.dtype.names, e)
    x=m.r32(0xe04b90)+0x2f4c; m.w32(x,m.r32(x)+20); m.clearprofile()
