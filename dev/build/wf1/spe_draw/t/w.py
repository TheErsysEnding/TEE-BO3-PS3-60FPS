import sys; sys.path.insert(0,'@BO3@/build/wf1/spe_draw/sim'); from draw import *
n,lo,hi=sys.argv[1],int(sys.argv[2],16),int(sys.argv[3],16); S=DSim('fire'); m=S.m; real=S.spu
def spu(j,prog,size,a):
    if S.name(j)!=n: return real(j,prog,size,a)
    m.call(SPUOPT,11,lo,hi); r=real(j,prog,size,a); m.call(SPUOPT,11,0); b=open(D+'sim/out/watch.bin','rb').read(); print(j.nr,' '.join('%x:%s'%(i*4,{1:'r',2:'w',3:'rw',4:'get<-'}.get(b[i],b[i])) for i in range(65536) if b[i])[:700]); return r
S.spu=spu; S.picture(); S.rest()
