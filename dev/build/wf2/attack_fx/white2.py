"""white2.py: texture registers of the white picture in the recordings, for every draw that uses it (any unit)"""
import sys, collections; sys.dont_write_bytecode=True; sys.argv=['x']; sys.path[:0]=['@BO3@/src','@BO3@/build/wf2/fx']; sys.stdout.reconfigure(encoding='utf8',errors='replace')
sys.path.insert(0,'@BO3@/build/wf2/mem'); import frame as F, numpy as np, tx; from cmdscan import walk, NAMES
for fr in ('frame2','frame3'):
    m=F.Mem(fr); H=F.starts(m); start=None; r=np.zeros(0x4000,np.uint32); C=collections.Counter(); n=0
    base,slot,ng=m.h[14],m.h[15],len(NAMES)
    best=max(H,key=lambda s:sum(1 for _ in walk(m,s))); print(fr,[hex(h) for h in H],hex(best))
    for a,me,V in walk(m,best):
        if isinstance(me,str): break
        if me>=0x20000: continue
        non=me>>16; me&=0xffff
        if me==0x1800:
            k=(V[0]>>4&0xfffff)-base-slot*2*ng
            if k==1: break
        for i,v in enumerate(V):
            x=me if non else me+4*i
            if x<0x10000: r[x>>2]=v
        if me==0x1808 and V[0]:
            for u in range(16):
                t=tx.info(r,u)
                if t['on'] and t['off']==0x2f41100: C[u,t['fmt'],t['w'],t['h'],t['mips'],'wrap',t['wrap'],'gamma',t['gamma'],'remap %x'%t['c1'],'filter %x'%t['filt'],'control0 %x'%t['c0'],'address %x'%t['addr'],'border %x'%int(r[(0x1a1c+32*u)>>2])]+=1; n+=1
    print(fr,n,'draws with the white picture')
    for k,v in C.most_common(12): print('  ',v,k)
