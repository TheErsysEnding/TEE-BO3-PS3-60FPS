from ndlib import *
for sn in ('fire','r20'):
    S=Snap(sn); u=S.u32; fd,vp=view(u); T=u(vp+1904)
    for i in range(24): print(sn,i,' '.join('%08x'%u(T+48*i+4*k) for k in range(12)))
