"""where the waiting for memory gathers: waittree.py name thread [min ms] - tree of the callers, only samples which wait for a load"""
import sys,collections; sys.path.insert(0,'@BO3@/src'); A=sys.argv[1:]; LIM=float(A[2]) if len(A)>2 else .15; sys.argv=['x',A[0],A[1],'1']
import prof, stall
import numpy as np
P=stall.R[:,4+stall.per*stall.th:4+stall.per*stall.th+stall.per].astype(np.int64); P=P[P[:,0]>>31==0]; W=set(p for q in stall.X for p in stall.X[q]); k=stall.k
class N(dict):
    n=0; w=0
root=N()
for r in P:
    pc=int(r[0]); ch=[]
    for x in [pc]+[int(y) for y in r[2:26]]:
        f=prof.fstart(x) if 0x10000<=x<0xdc3600 else (0 if x<0x10000 else x&~0xffff)
        if f==0: break
        if not ch or ch[-1]!=f: ch.append(f)
    w=pc in W; t=root
    for f in ch[::-1]:
        t=t.setdefault(f,N()); t.n+=1; t.w+=w
def show(t,lv):
    for f,c in sorted(t.items(),key=lambda x:-x[1].w):
        if c.w*k<LIM: continue
        # skip levels which only pass everything on
        one=[x for x in c.values() if x.w>=.97*c.w]
        if one: show(c,lv); continue
        print('%s%x %s  wartet %.2f von %.2f ms'%('  '*lv,f,prof.nm(f) if prof.nm(f)!='%x'%f else '',c.w*k,c.n*k)); show(c,lv+1)
show(root,0)
