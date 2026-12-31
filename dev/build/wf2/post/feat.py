"""feat.py: features of the passes (units-only packing) of the 17 edge smoothing forms against the cycles that the model does not explain"""
import sys, itertools; sys.argv=['x']; sys.path.insert(0,'@BO3@/build/wf2/post')
from fit2 import *
import ir
o=dict(cyc2.DEF,mode=1,three=1,coi=1); NM=[]; R=[]
def feats(b,L):
    P=cyc2.pack(L,o); I=ir.load(b); mp={id(x):y for x,y in zip(L,I)}; F={}
    def add(k,v=1): F[k]=F.get(k,0)+int(bool(v))
    prev=None
    for p in P:
        t=p.tex; u0=p.u[0]; u1=p.u[1]
        rd=lambda i,w: any(i.regs.get(r,0)&c for r,c in w.items())
        tw={t.dreg:cyc2.comps(t)} if t else {}
        add('both u1 read the TEX',t and len(u1)==2 and all(rd(i,tw) for i in u1)); add('u1 reads the TEX',t and any(rd(i,tw) for i in u1))
        add('u0 op + TEX',t and len(u0)>0); add('u0 op + TEX + 2 u1',t and u0 and len(u1)==2); add('TEX + 2 u1',t and len(u1)==2)
        add('u1 two targets',len({i.dreg for i in u1 if i.dst!=63})>1); add('u0 two targets',len({i.dreg for i in u0 if i.dst!=63})>1); add('u1 two half targets',len({(i.dst,i.half) for i in u1 if i.dst!=63})>1)
        add('regs written 2',len(p.wr)>1); hw={(i.dst if i.half else 2*i.dst) for i in p.ins if i.dst!=63}; add('halves written >2',len(hw)>2); add('halves written >3',len(hw)>3)
        c=[mp[id(i)].cond!=7 for i in p.ins]; add('conditional',any(c)); add('conditional with others',any(c) and not all(c)); add('two conditional',sum(c)>1); add('sets CC',any(i.dst==63 for i in p.ins)); add('u0 sets CC beside another',any(i.dst==63 for i in u0) and len(u0)>1)
        add('two numbers in the pass',sum(i.num for i in p.ins)>1); add('number in u0 and u1',any(i.num for i in u0) and any(i.num for i in u1)); add('MOV input beside RCP',any(i.att is not None and i.op=='mov' for i in u0) and any(i.op in cyc2.RCPS for i in u0))
        add('32 bit target',any(not i.half and i.dst!=63 for i in p.ins)); add('dependent TEX',t and t.att is None); add('TEX after u0 op writes same reg',t and any(i.dreg==t.dreg for i in u0))
        add('u0 reads reg written by TEX before',prev and prev.tex and any(i.regs.get(prev.tex.dreg,0)&cyc2.comps(prev.tex) for i in u0)); add('u0 reads u1 of the pass before',prev and any(rd(i,prev.w[1]) for i in u0+([t] if t else [])))
        add('u0 MIN etc',any(i.op in cyc2.MM for i in u0)); add('u0 MIN etc beside TEX',t and any(i.op in cyc2.MM for i in u0)); add('scale',any(getattr(i,'scale',0) for i in p.ins)); add('scale u0',any(getattr(i,'scale',0) for i in u0)); add('u0 zw before TEX, not w',t and any(cyc2.lanes(i)&4 for i in u0))
        add('u1 xy beside zw/w',len(u1)==2 and not (cyc2.lanes(u1[0])|cyc2.lanes(u1[1]))&0 and any(cyc2.lanes(i)==8 for i in u1)); add('u1 z or y alone',any(cyc2.lanes(i) in (2,4) for i in u1)); add('u1 single x',any(cyc2.lanes(i)==1 for i in u1))
        prev=p
    F['passes']=len(P); return F
if __name__=='__main__':
    D=[(n,v,feats(b,L)) for n,v,L,b in FXV]; K=sorted({k for _,_,f in D for k in f}); res=[v-f['passes'] for _,v,f in D]; print(' '.join('%6.2f'%x for x in res),' unexplained'); [print(' '.join('%6d'%f.get(k,0) for _,_,f in D),'',k) for k in K]
    import numpy as np
    A={k:np.array([f.get(k,0) for _,_,f in D],float) for k in K if k!='passes'}; y=np.array(res); out=[]
    KK=list(A)
    for r in (1,2,3):
        for S in itertools.combinations(KK,r):
            s=sum(A[k] for k in S); d=y-s; c=np.median(d); e=np.abs(d-c).sum(); out.append((e,abs(c),round(c,2),S))
    out.sort(key=lambda x:x[0]); 
    for x in out[:25]: print('%.2f const %.2f'%(x[0],x[2]),x[3])
