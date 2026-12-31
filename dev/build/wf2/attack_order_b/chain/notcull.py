"""notcull.py rec: figure surfaces the culling program leaves alone: why, how many corners, how much of them is outside / back side by the exact rules"""
import sys; sys.path.insert(0,'@BO3@/build/wf2/attack_order_b/chain'); rec=sys.argv[1]
from surf import *; import ocnt as cnt; from tric import fifo
m,L,eye=table(rec,'../sim/stat.json' if rec=='frame2' else '../sim/stat3.json'); R=match(m,L); S=[d for d in L if d.step in (14,15) and d.k=='SKIN']; cnt.SGN=-1; W=main_words(m); u=lambda a:int(W[(a-0x30000000)//4]); T=collections.Counter()
NB={(d.step,d.no):int(sm.attr(d,15,np.unique(sm.indices(d))).max())+1 for d in S}; texbones(m,[d for d in S if NB[d.step,d.no]>122])
for d in S:
    r=R.get(drawkey(d))
    if r is None: print('no record',d.step,d.no); continue
    s,w,b=r; w=[int(x) for x in w]; b=[int(x) for x in b]; fl=w[5]; a=w[10]; p=b[13]; q=b[15]; a=(a-0xc0000000 if a>>30==3 else (a-0x30000000)|0x80000000) if fl&0x400 else a+b[16]
    nv,nt=w[6]>>16,w[6]&0xffff; why=[]
    if not a>>31: why.append('list in chip memory')
    if not p>>31: why.append('corners in chip memory')
    if not q>>31: why.append('weights in chip memory')
    if fl&0x83!=0x83: why.append('flags %x'%fl)
    if nv>4096: why.append('corners %d'%nv)
    if nt*6+512>0x7800: why.append('triangles %d'%nt)
    if (p+w[8])&15: why.append('odd place of the corners')
    if q&7: why.append('odd place of the weights')
    v=int(fifo(sm.indices(d).reshape(-1))); T['all']+=v
    if why:
        z=cnt.keep(d,near=4.0,marg=.25,add=.125); k=z[1] if z else np.ones(nt,bool); I=sm.indices(d).reshape(-1,3)[k]; n=int(fifo(I.reshape(-1))) if len(I) else 0; T['not cullable']+=v; T['of them needed']+=n; print('step %d draw %d surface %x nv %d nt %d corners %d needed %d : %s'%(d.step,d.no,s,nv,nt,v,n,', '.join(why)))
print(rec,dict(T))
