"""eqone.py name: the largest differences of eqtest again, with all inputs at full precision"""
import sys; A=sys.argv[1:]; sys.argv=['x']; sys.path[:0]=['@BO3@/build/wf2/fx','@BO3@/src']
import eqtest as Q; from fxlib import *; import fxgen, numpy as np, fpdis
T=templates(); rng=np.random.default_rng(int(A[1]) if len(A)>1 else 5); name=A[0]; t=T[name]; r=fxgen.ROLE[name]; N=20000; p,c=fxgen.asm(fxgen.text(name)); con=[(i,0,P) for i,P in c.items()]
out=[]
for white in (0,1):
    if 'k' not in r and not white: continue
    for one in (0,1):
        for lev in Q.LEV if 'l' in r else Q.LEV[:1]:
            for k,sc,ti,fl,ex,des in [(10,1,(.4867,.681,.8058),0,.1077,0),(128,1,(1,1,1),0,.1077,0),(0,1,(0,0,0),0,.5,0),(3,2,(1,.2,.05),1,.3,0),(10,1,(.4867,.681,.8058),0,1.2,.6)]:
                if fl and 'f' not in r: continue
                IN,TX,I=Q.inputs(rng,N,white,one); v0=Q.numbers(name,k,lev,sc,ti,fl,ex,des,(0,0)); v1=Q.numbers(name,k,lev,sc,ti,fl,ex,des,(white,one)); o=Q.run(fill(t.prog,t.con,v0),IN,TX,N,out32=t.head[1]&0x40); n=Q.run(fill(p,con,v1),IN,TX,N)
                cl=lambda x:np.where(np.isnan(x),0,np.clip(x,0,1)); o2,n2=cl(o),cl(n)
                if name in fxgen.GUARD: d=np.abs(o2-n2)*255
                else: d=np.concatenate([np.abs(o2[:3]*o2[3]-n2[:3]*n2[3]),np.abs(o2[3:]-n2[3:])])*255
                m=d.max(0)
                for i in np.nonzero(m>1)[0]: out.append((float(m[i]),white,one,lev,k,ex,des,'f',float(IN[12][0][i]),'p1',I['p1'][:,i].tolist(),'p2',TX(0,None,0,[2])[:,i].tolist(),'old',o[:,i].tolist(),'new',n[:,i].tolist()))
out.sort(key=lambda x:-x[0]); print(len(out)); [print(x) for x in out[:14]]
