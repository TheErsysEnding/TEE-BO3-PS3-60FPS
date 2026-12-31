"""shseq.py rec step first n: raw commands of the draws first..first+n-1 of a step (from the end of the draw before)"""
import sys; sys.path.insert(0,'@BO3@/build/wf2/attack_order_b/chain'); rec=sys.argv[1]; st,f,n=map(int,sys.argv[2:5])
from surf import *
m,L,eye=table(rec,'../sim/stat.json' if rec=='frame2' else '../sim/stat3.json')
A=[d.addr for d in L if d.step==st and f-1<=d.no<f+n]; best=None
for h in sm.frame_start(m):
    k=sum(1 for x in sm.walk(m,h))
    if best is None or k>best[0]: best=(k,h)
on=0
for a,me,V in sm.walk(m,best[1]):
    if on: print('%08x %s %3d %s'%(a,me if isinstance(me,str) else '%05x'%me,len(V),' '.join('%08x'%v for v in V[:16])))
    if a==A[0] or a-4==A[0] or a+4==A[0]: on=1
    if on and (a==A[-1] or a-4==A[-1]): break
