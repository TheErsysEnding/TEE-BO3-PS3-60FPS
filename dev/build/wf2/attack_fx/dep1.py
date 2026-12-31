"""dep1.py: texture unit 1 (depth of the scene) of the effect draws, projection constants, range of the own depth z/w and of w"""
import sys; A=sys.argv[1:] or ['frame2','frame3']; sys.argv=['x']; sys.path[:0]=['@BO3@/build/wf2/shadow','@BO3@/build/wf2/fx']
from sm import *
import inspect
for rec in A:
    m=M(rec); print(rec); k=0; mx=0
    for d in draws(m,[36]):
        if not d.prim: continue
        if k==0:
            for u in range(3): print('unit',u,['%x'%d.G.get(0x1a00+0x20*u+4*i,0) for i in range(8)],'%x'%d.G.get(0x1840+4*u,0))
            print('viewport scale/off',[struct.unpack('>f',struct.pack('>I',d.G.get(0xa20+4*i,0)))[0] for i in range(8)],'range',[struct.unpack('>f',struct.pack('>I',d.G.get(0x394+4*i,0)))[0] for i in range(2)])
            C=getattr(d,'C',None); print([a for a in dir(d) if a[0]!='_'])
            for c in (372,373,374,375,389,390,392): print(c, None if C is None else [float('%.6g'%x) for x in C[c]])
        k+=1
        I=indices(d); U=np.unique(I); p=attr(d,0,U); C=d.C; w0=p[:,:3]*C[392][3]+C[392][:3]; W=np.c_[w0,np.ones(len(w0))]; V=W@np.array([C[376],C[377],C[378],C[379]],np.float64); P_=V@np.array([C[372],C[373],C[374],C[375]],np.float64); z=P_[:,2]/P_[:,3]; ok=P_[:,3]>0
        if ok.any(): mx=max(mx,z[ok].max()); 
        if k<8 or ok.any() and z[ok].max()>1: print(d.no,'w %.1f..%.1f z/w %.5f..%.5f'%(P_[:,3].min(),P_[:,3].max(),z[ok].min() if ok.any() else 0,z[ok].max() if ok.any() else 0))
    print('largest z/w',mx)
