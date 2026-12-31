"""how is a big sprite drawn? registers, corner data, vertex program (from a recorded picture)"""
import sys, struct, numpy as np; sys.path[:0]=['@BO3@/build/wf2/mem','@BO3@/src']; sys.stdout.reconfigure(encoding='utf8',errors='replace')
from frame import Mem
r=sys.argv[1]; D=[int(x) for x in sys.argv[2].split(',')]; m=Mem(r); z=np.load(r+'.npz',allow_pickle=True); R=np.load(r+'_reg.npy',mmap_mode='r'); st=z['step']; idx=np.nonzero(st==36)[0]; print(z.files, z['vp'].shape if hasattr(z['vp'],'shape') else type(z['vp']))
for d in D:
    i=idx[d]; g=lambda x:int(R[i][x>>2]); print('--- draw',d,'row',i,'prim',z['prim'][i],'idx',z['idx'][i],'first',z['first'][i],'addr %x'%z['addr'][i],'vp',z['vp'][i])
    print('attributes', [(a,'%x'%g(0x1740+4*a),'%x'%g(0x1680+4*a)) for a in range(16) if g(0x1740+4*a)>>4&15],'index %x %x'%(g(0x181c),g(0x1820)),'masks %x %x'%(g(0x1ff0),g(0x1ff4)),'freq %x'%g(0x1fc0),'base %x %x'%(g(0x1738),g(0x173c)),'1efc',hex(g(0x1ef8)),'fp %x ctrl %x'%(g(0x8e4),g(0x1d60)))
    print('tex', [(u,'%x'%g(0x1a00+32*u),'%x'%g(0x1a04+32*u),'%x'%g(0x1a08+32*u),'%x'%g(0x1a0c+32*u),'%x'%g(0x1a14+32*u),'%x'%g(0x1a18+32*u),'%x'%g(0x1840+4*u)) for u in range(16) if g(0x1a0c+32*u)>>31])
    ia=g(0x181c); ib=0x30000000+ia if g(0x1820)&1 else 0xc0000000+ia; fi=int(z['first'][i]); ix=struct.unpack('>6H',m.b(ib+2*fi,12)); print('indices',ix)
    for a in range(16):
        f=g(0x1740+4*a)
        if f>>4&15:
            o=g(0x1680+4*a); s=f>>8&255; b=(0x30000000 if o>>31 else 0xc0000000)+(o&0x7fffffff); n=f>>4&15; t=f&15
            for k in sorted(set(ix)): 
                w=m.b(b+s*k,16); print('  attr',a,'fmt',t,'n',n,'stride',s,'v',k, struct.unpack('>%df'%min(n,4),w[:4*min(n,4)]) if t==2 else w[:n].hex() if t in(4,7) else struct.unpack('>%dH'%n,w[:2*n]))
