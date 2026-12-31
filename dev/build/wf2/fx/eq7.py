"""eq7.py [names] [-f] [-n] [-v]: eqtest.py for the templates of fxgen7.py: also with the mark w (no soft edge; then s = 0 in every pixel as the vertex program gives it for the fade distance 0)"""
import sys; A=sys.argv[1:]; sys.argv=['x']+[a for a in A if a in('-f','-n')]; sys.path[:0]=['@BO3@/build/wf2/fx']
import eqtest as E, fxgen, fxgen7, numpy as np, collections, struct
from fxlib import templates, fill
def test(name,T,rng,N=16000,err=None,text=None):
    t=T[name]; r=fxgen.ROLE[name]; p,c=fxgen.asm((text or fxgen7.text)(name)); con=[(i,0,P) for i,P in c.items()]; W=collections.Counter(); worst=[]
    if err: p=err(p)
    for white in (0,1):
        if 'k' not in r and not white: continue
        for one in (0,1):
          for ns in (0,1):
            for lev in E.LEV if 'l' in r else E.LEV[:1]:
                for k,sc,ti,fl,ex,des in [(10,1,(.4867,.681,.8058),0,.1077,0),(128,1,(1,1,1),0,.1077,0),(0,1,(0,0,0),0,.5,0),(3,2,(1,.2,.05),1,.3,0),(10,1,(.4867,.681,.8058),0,1.2,.6)]:
                    if fl and 'f' not in r: continue
                    IN,TX,I=E.inputs(rng,N,white,one)
                    if ns: IN[12][3]=0
                    v0=E.numbers(name,k,lev,sc,ti,fl,ex,des,(0,0)); v1=E.numbers(name,k,lev,sc,ti,fl,ex,des,(white,one)); i=r.index('d'); v1[i]=(des,white,one,ns); o=E.run(fill(t.prog,t.con,v0),IN,TX,N,out32=t.head[1]&0x40); n=E.run(fill(p,con,v1),IN,TX,N)
                    cl=lambda x:np.where(np.isnan(x),0,np.clip(x,0,1)); o,n=cl(o),cl(n)
                    d=np.abs(o-n)*255 if name in fxgen.GUARD else np.concatenate([np.abs(o[:3]*o[3]-n[:3]*n[3]),np.abs(o[3:]-n[3:])])*255
                    m=d.max(0); thin=(I['z']>1)&(I['z']<1.0001)&(ns==0); W['left out']+=int(thin.sum()); m=np.where(thin,0,m); W['pixels']+=N; W['>0.5']+=int((m>.5).sum()); W['>1']+=int((m>1).sum()); W['>2']+=int((m>2).sum()); worst.append((float(m.max()),white,one,ns,lev,k,fl,des))
    worst.sort(key=lambda x:-x[0]); print(name,dict(W),'largest %.2f'%worst[0][0],flush=True)
    if '-v' in A or W['>1']: [print('    ',x) for x in worst[:4]]
    return W
if __name__=='__main__':
    T=templates(); rng=np.random.default_rng(7)
    for n in [a for a in A if a[0]!='-'] or list(fxgen.ROLE): test(n,T,rng)
