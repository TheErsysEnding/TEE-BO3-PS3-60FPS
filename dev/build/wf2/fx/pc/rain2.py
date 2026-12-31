"""rain2.py frame..: the drops of the particle clouds: which of them can touch the picture at all (clip space, exact corners), number per draw"""
import sys; sys.path[:0]=['@BO3@/build/wf2/vp']
from vplib import *; import numpy as np
f32=lambda v: struct.unpack('>f',struct.pack('>I',v))[0]
def quads(m,d):
    C=np.zeros((512,4),np.float32)
    for q,v in d.const.items(): C[q>>2,q&3]=f32(v)
    pos=np.frombuffer(m.b(0x30000000+(d.off[0]&0x7fffffff),2048*6),'>i2').reshape(-1,3).astype(np.float64)/32767; tc=np.frombuffer(m.b(0x30000000+(d.off[8]&0x7fffffff),8),'u1').reshape(4,2)/255
    p0=d.idxaddr if d.idxaddr<0x80000000 else d.idxaddr&0x7fffffff; ix=np.concatenate([np.frombuffer(m.b(0x30000000+p0+2*f,2*n),'>u2') for f,n in d.batches])
    return C,pos,tc,ix
def clip(C,pos,tc):
    w=pos[:,:1]*C[376]+pos[:,1:2]*C[377]+pos[:,2:3]*C[378]+C[379]; o=np.zeros((len(pos),4,4))
    for k in range(4):
        a,b=tc[k,0]-1,tc[k,1]-.5; q=a*C[388,:2]+b*C[388,2:]; v=w+q[0]*C[400]+q[1]*C[401]; v[:,3]=w[:,3]
        o[:,k]=v[:,1:2]*C[373]+v[:,:1]*C[372]+v[:,2:3]*C[374]+v[:,3:4]*C[375]
    return o
if __name__=='__main__':
    for name in sys.argv[1:]:
        m=Mem().cmd('@BO3@/logs/snap/%s/frame.cmd'%name) if name.startswith('frame') else Mem().cmd(name); k=0; tot=vis=0
        for d in frame(m,consts=True,allstate=True):
            if d.vp!=0x3301cab0: continue
            C,pos,tc,ix=quads(m,d); q=ix.reshape(-1,6)
            if k==0: print('texture corners',tc.tolist(),'first indices',ix[:12].tolist(),'numbers',ix.min(),ix.max(),'pattern always the same',all((q-q[:,:1]==q[0]-q[0,0]).ravel()),'positions min/max',pos.min(0),pos.max(0))
            P=(q[:,0]//4); c=clip(C,pos[P],tc); w=c[...,3]; out=np.zeros(len(P),bool)
            for s in (c[...,0]>w,c[...,0]<-w,c[...,1]>w,c[...,1]<-w,w<=0): out|=s.all(1)
            tot+=len(P); vis+=(~out).sum(); k+=1; print(name,'draw',k,'first',d.batches[0],'particles',P.min(),'..',P.max(),'inside',int((~out).sum()),'of',len(P),'centre distance %.0f'%np.linalg.norm(C[379,:3]),'size %.0f'%C[376,0])
        print(name,'all',tot,'inside of the view',vis)
