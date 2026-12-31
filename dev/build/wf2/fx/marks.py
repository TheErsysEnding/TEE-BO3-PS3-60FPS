"""marks.py: for every finished program of the effect draws of frame2 / frame3: is the mask picture white, are the two pictures the same in all its draws -> x/mk2.json, x/mk3.json"""
import sys; sys.argv=['x']; sys.path[:0]=['@BO3@/build/wf2/shadow','@BO3@/build/wf2/fx']
from sm import *; import tx, json; from sp3 import RG
D='@BO3@/build/wf2/fx/'
for k in (2,3):
    J=json.load(open(D+'out/s%d.json'%k)); c=J['cols']; H={(d[1],d[2]):(d[c.index('fp')],4*d[c.index('shadedq')],d[c.index('tri')]) for d in J['draws']}; m=M('frame%d'%k); R={}; T=[]
    for st in (31,36,41):
        for d in draws(m,[st]):
            if not d.prim: continue
            h,n,t=H.get((st,d.no),(None,0,0))
            if h is None: continue
            t2=tx.info(RG(d.G),2); t0=tx.info(RG(d.G),0); one=None; f0=None
            try:
                I=indices(d); U=np.unique(I); uv=attr(d,8,U); one=bool((uv[:,:2]==uv[:,2:4]).all()); b=attr(d,9,U); f0=bool((b[:,0]==0).all()) if b is not None and len(b) else None
            except Exception as e: one=None
            w=t2['off']==0x2f41100 and t2['w']==8 and t2['h']==8
            r=R.setdefault(h,[1,1,0,0]); r[0]&=int(w); r[1]&=int(bool(one)); r[2]+=n; r[3]+=1; T.append((st,d.no,h,n,int(w),one,f0,'%x'%t2['off'],'%x'%t0['off'],t0['w'],t0['h']))
    json.dump(dict(marks=R,draws=T),open(D+'x/mk%d.json'%k,'w')); print('frame',k)
    for h,r in sorted(R.items(),key=lambda x:-x[1][2])[:24]: print(h,'white',r[0],'one',r[1],'pixels',r[2],'draws',r[3])
