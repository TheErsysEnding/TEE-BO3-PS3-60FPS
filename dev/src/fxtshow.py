"""fxtshow.py name [side]: table of the times recorded by fxt.py: start after the first point and duration, by state (off = the thing was switched off) and by what happened (pause, shot without hit, hit)"""
import sys,json; sys.path.insert(0,'@BO3@/src'); A=sys.argv[1:]; sys.argv=['x']
import numpy as np, fxt
Q=json.load(open('@BO3@/logs/fxt_%s.json'%A[0])); C={}; n=fxt.n
for var,order,side,R,P,B,hit in Q:
    if len(A)>1 and side!=int(A[1]) or len(B)!=len(order): continue
    t=[r[0] for r in R]; shots=sorted(x for b in B for x in b)
    for p in P:
        i=max((j for j in range(len(t)) if (p[0]-t[j])&0xffffffff<0x7fffffff),default=None)
        if i is None or i+1>=len(t) or max(p[3:])>=65535: continue
        a=min([i-x for x in shots if x<=i] or [99]); h=min([i-x for x in hit if x<=i] or [99]); nx=min([x-i for x in shots if x>i] or [99]); b=max([k for k,z in enumerate(B) if z[0]-3<=i] or [0]); st='' if order[b] else ' '+var+' aus'
        c='Treffer' if h<=5 else 'Schuss' if a<=5 else 'ohne' if a>12 and nx>2 else None
        if c: C.setdefault(c+st,[]).append([((t[i+1]-t[i])&0xffffffff)/79800]+[x*32/79800 for x in p[3:]])
K=[k for k in ('ohne','ohne fx aus','ohne blood aus','Schuss','Schuss fx aus','Schuss blood aus','Treffer','Treffer fx aus','Treffer blood aus') if k in C]; M={k:np.array(C[k]) for k in K}
print('%-22s'%''+''.join('%20s'%k for k in K)); print('%-22s'%'Bilder'+''.join('%20d'%len(M[k]) for k in K)); print('%-22s'%'Bildzeit ms'+''.join('%20.2f'%M[k][:,0].mean() for k in K))
for j,(a,nm) in enumerate(fxt.SITES): print('%-22s'%nm+''.join('%12.2f +%6.2f'%(M[k][:,1+2*j].mean(),(M[k][:,2+2*j]-M[k][:,1+2*j]).mean()) for k in K))
