import sys; sys.path.insert(0,'@BO3@/build/wf1/spe_fx/ov'); import cmp as C, numpy as np
from cmp import *
J=json.load(open(O+'live.json')); S=Sim('fire',T35,order='lazy',skip=['entity_offload_spu']); m=S.m; real=S.spu; at=setup(S,J); st=[0]
def spu(j,prog,size,a):
    n=S.name(j)
    if n not in at or st[0]: return real(j,prog,size,a)
    m.keep()
    try: real(j,*at[n],a)
    except Exception as e:
        L=open('@BO3@/build/wf1/spe_fx/sim/out/ls.bin','rb').read(); w=lambda a,n=1: struct.unpack('>%dI'%n,L[a:a+4*n]); f=lambda a,n: np.array(struct.unpack('>%df'%n,L[a:a+4*n]),dtype=np.float32)
        mn,mx,a_,b_=w(0x100,4); lo,hi=f(mn,3),f(mx,3); n=w(0x1cc10)[0]; e=w(0x1cc20)[0]; P=w(0x1cc40)[0]; sysp=w(w(0x389d0)[0]+208)[0]; cells=m.r32(sysp+392); print('new',a_,'old',b_,lo,hi,'cells %x'%cells)
        for x in w(e,n):
            c=x>>22; q=np.array(m.rf(cells+48*c,6),dtype=np.float32); ov=all(lo-q[3:]<0) and all(q[:3]-hi<0); k=x>>5&31; pl=np.array(m.rf(P+20*(x>>10&4095),5*k),dtype=np.float32).reshape(k,5) if x&31==0 else f(w(0x1cc30)[0],5*k).reshape(k,5)
            d=[(p[1]*(lo[1] if p[1]<0 else hi[1])+p[3])+(p[0]*(lo[0] if p[0]<0 else hi[0])+p[2]*(lo[2] if p[2]<0 else hi[2])) for p in pl]; print(c,x>>10&4095,k,'overlap',ov,'inside',all(v>0 for v in d),['%.2f'%v for v in d] if ov else '')
        for q in range(n,0,-1): v=w(0x200+16*q,4); print('entry %d cell %d first %d: code %d %08x %08x'%(n-q,v[0]>>22,v[0]>>10&4095,v[1],v[2],v[3]))
        T=J['sym']['tags']
        for s in range(16):
            for k in range(3):
                l=w(T+16*s+4*k)[0]
                if not l: continue
                x=L[0x3a180+(s*3+k)*128:][:128]; y=m.read(l*128,128)
                if x!=y: print('line %x set %d way %d at %x differs at'%(l*128,s,k,0x3a180+(s*3+k)*128),' '.join('%x:%s/%s'%(i,x[i:i+4].hex(),y[i:i+4].hex()) for i in range(0,128,4) if x[i:i+4]!=y[i:i+4])[:300])
        st[0]=1; raise SystemExit
    m.reset(); return real(j,prog,size,a)
S.spu=spu; S.picture()
