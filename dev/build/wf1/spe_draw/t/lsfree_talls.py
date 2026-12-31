# untouched pieces of the local store per program, all jobs of both snapshots (full scene)
import sys, pickle; sys.path.insert(0,'@BO3@/build/wf1/spe_draw/sim'); from draw import *
R={}
for sn in ('fire','r20c'):
    S=DSim(sn); m=S.m; real=S.spu
    def spu(j,prog,size,a):
        n=S.name(j)
        if n not in DR: return real(j,prog,size,a)
        m.call(SPUOPT,10); r=real(j,prog,size,a); m.call(SPUOPT,10); b=open(D+'sim/out/lsmap.bin','rb').read(); f=b[:0x4000]; low=struct.unpack('<I',b[0x4000:0x4004])[0]; q=R.setdefault(n,[bytearray(0x4000),0x40000]); 
        for i in range(0x4000):
            if f[i]: q[0][i]|=f[i]
        q[1]=min(q[1],low); return r
    S.spu=spu; S.picture(); S.rest(); m.close()
SZ={'r_shaderpatch_ps3':32672,'r_draw_depth':89856,'r_draw_lit':132704,'r_draw_lit_bsp':75056,'r_draw_lit_static_model':79856}
for n,(f,low) in R.items():
    P=[];s=None
    for i in range(0x400,0x4000):
        if not f[i]:
            if s is None: s=i
        elif s is not None:
            if i-s>=16: P.append((s*16,i*16))
            s=None
    end=0x4000+SZ[n]; print(n,'image to %x, lowest stack %x'%(end,low)); print('   behind the image:',' '.join('%x..%x(%d)'%(a,b,b-a) for a,b in P if b>end))
pickle.dump({n:(bytes(f),low) for n,(f,low) in R.items()},open(D+'sim/out/lsfree_talls.pkl','wb'))
