"""dcopy.py rec: what stands in the copy of the depth (texture 1 of the effects)"""
from sp3 import *
for rec in (sys.argv[1:] or ['frame2','frame3']):
    m=M(rec)
    for d in draws(m,[36]):
        t=tx.info(RG(d.G),1)
        if d.prim and t['on']: break
    print(rec,{k:(hex(v) if isinstance(v,int) else v) for k,v in t.items()})
    base=(0xc0000000 if t['loc']==1 else 0x30000000)+t['off']; w,h=t['w'],t['h']; b=m.arr(base,t['pitch']*h,np.uint8).reshape(h,t['pitch'])
    print('pitch',t['pitch'],'first bytes',bytes(b[300,1000:1032]).hex(' ',4))
    f=np.frombuffer(b[:,:4*w].tobytes(),'>f4').reshape(h,w); print('as float: min %g max %g, >1: %d, ==1: %d, <=0: %d, nan %d'%(np.nanmin(f),np.nanmax(f),(f>1).sum(),(f==1).sum(),(f<=0).sum(),np.isnan(f).sum())); print(np.sort(f[f>1])[::max(1,(f>1).sum()//10)][:12])
