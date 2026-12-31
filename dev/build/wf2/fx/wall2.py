"""wall2.py: soft edge numbers of all effect draws: constants 466 467, own distance, fade distance s"""
from sp3 import *; import collections
for rec in ('frame2','frame3'):
    m=M(rec); seen=collections.Counter()
    for d in draws(m,[36]):
        if not d.prim: continue
        I=indices(d); U=np.unique(I); p=attr(d,0,U); c=attr(d,3,U); b=attr(d,9,U); C=np.frombuffer(d.C.astype('>u4').tobytes(),'>f4').astype(np.float32).reshape(512,4)
        k=(tuple(C[466]),tuple(C[467]))
        if not seen[k]: print(rec,'c466',C[466],'c467',C[467],'c392',C[392],'c379',C[379])
        seen[k]+=1
        if p is None or b is None: print(d.no,'no data'); continue
        q3=p[:,:3]*C[392][3]+C[392][:3]; r=q3[:,0:1]*C[376]+q3[:,1:2]*C[377]+q3[:,2:3]*C[378]+C[379]; q=r[:,0:1]*C[372]+r[:,1:2]*C[373]+r[:,2:3]*C[374]+r[:,3:4]*C[375]
        s=(b[:,2]>=C[466][0])/np.maximum(b[:,2]*C[466][1],C[466][3])
        print('%2d corners %4d w %.1f .. %.1f own depth %.5f .. %.5f  t1.z %s  1/s %s'%(d.no,len(U),q[:,3].min(),q[:,3].max(),(q[:,2]/q[:,3]).min(),(q[:,2]/q[:,3]).max(),sorted(set(np.round(b[:,2],4)))[:5],sorted({round(float(1/x),2) if x>0 else 0 for x in s})[:5]))
