"""entstate.py: state at the beginning of the entity loops of both walks (192d0c movement, 192354 rays) in the main picture"""
import sys; sys.path.insert(0,'@BO3@/build/wf1/r2_rays'); from tpic import *
for snap in ('fire','r20c'):
    m=rig(snap,'main'); m.option('cleanstack',1); L=[]; R=[]
    def h(mm):
        r=[x&0xffffffff for x in mm.regs.r]; q=r[29]; g=mm.r32(0xf373f4); L.append(('q%%16=%d'%(q%16),'skip',mm.r32(q+96),'flags&6',mm.r32(g+0x8ebd0)&6,'special',mm.r32(g+0x8ebb0),'client',r[27]&0xff,'cg0 %x cents %x'%(g,mm.r32(0xf373fc)),'res52',mm.read(r[31]+52,1)[0],'fr',mm.rf(r[31]+16),'first',r[24]&0xffff)); return 'original'
    def k(mm): r=[x&0xffffffff for x in mm.regs.r]; q=r[28]; R.append(('q%%16=%d'%(q%16),'skip',r[26],'cb %x'%mm.r32(r[31]+44),'fr',mm.rf(r[30]+16),'first',r[21]&0xffff)); return 'original'
    m.hook(0x192d0c,py=h,args=0); m.hook(0x192354,py=k,args=0); x=run(m,'main'); print(snap,x.stop,'movement',len(L))
    for x in L: print('  ',x)
    print(' rays',len(R))
    for x in R[:14]: print('  ',x)
    m.close()
