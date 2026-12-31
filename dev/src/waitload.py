"""which loads wait inside of a function and everything below it: waitload.py name thread fn [n]"""
import sys; A=sys.argv[1:]; sys.argv=['x',A[0],A[1],'1']; sys.path.insert(0,'@BO3@/src')
import contextlib,io,stall,prof,d,collections,numpy as np
F=int(A[2],16); n=int(A[3]) if len(A)>3 else 24
P=stall.R[:,4+stall.per*stall.th:4+stall.per*stall.th+stall.per].astype(np.int64); P=P[P[:,0]>>31==0]; k=stall.k
load={p:q for q in stall.X for p in stall.X[q]}; C=collections.Counter(); H={}; al=0
for r in P:
    fr=[prof.fstart(int(x)) if 0x10000<=x<0xdc3600 else 0 for x in r[2:24]]; pc=int(r[0]); own=prof.fstart(pc) if 0x10000<=pc<0xdc3600 else 0
    if own!=F and F not in fr: continue
    al+=1
    if pc in load: q=load[pc]; C[q]+=1; H.setdefault(q,collections.Counter())[' < '.join('%x'%x for x in (fr[:fr.index(F)] if F in fr else [])[:4])]+=1
print('== %x %s: wartet %.2f von %.2f ms'%(F,A[1],sum(C.values())*k,al*k))
for q,c in C.most_common(n): print('%.3f  %x (%x) %-22s | %s | %s'%(c*k,q,prof.fstart(q),d.line(q),' ; '.join(d.line(q-4*i) for i in (3,2,1)),H[q].most_common(1)[0][0]))
