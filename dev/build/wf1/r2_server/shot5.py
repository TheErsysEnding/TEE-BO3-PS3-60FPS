"""shot5.py snap: every trace of a shot: start, end, mask, skip, result (fraction, entity, part, surface), cost of the trace in the model"""
import sys; sys.path.insert(0,'@BO3@/build/wf1/r2_server'); import sv, collections, struct; from shot import *
snap=sys.argv[1]; m,cl=setup(snap); g=m.r32(0x17bb2e8+468); MS=3192e3; f3=lambda a: struct.unpack('>3f',m.read(a,12)); L=[]
lt=m.r32(0x1744a00+2412); m.w32(g+4,lt-30); T=lt-30; m.option('mode',2); m.costs('game')
def enter(m):
    r=[x&0xffffffff for x in m.regs.r[3:11]]; L.append((r,f3(r[1]),f3(r[2]),[m.name(x) for x in m.chain(m.regs)[1:4]],m.regs.lr)); return 'original'
def leave(m):
    r,a,b,ch,lr=L[-1]; t=m.read(r[0],96); print('   (%.2f %.2f %.2f) -> (%.2f %.2f %.2f)'%(a+b),' '.join('%x'%v for v in r),'site %x'%lr,ch[:3]); print('       result',' '.join('%08x'%x for x in struct.unpack('>24I',t))); return 'original'
m.hook(0x5f0c58,py=enter,log=False)
for fr in range(2):
    r=m.call(0x328340,lt+50*(fr+1),limit=10**8,check=False)
    for j in range(2):
        L.clear(); T+=25; m.w32(cl+19548,T); m.w32(0xffffffff&0,0) if 0 else None; r=m.call(0x2aa9f8,0,limit=10**8,check=False); print('cmd',fr,j,r.n)
        for r_,a,b,ch,lr in L: print('   (%.2f %.2f %.2f) -> (%.2f %.2f %.2f)'%(a+b),' '.join('%x'%v for v in r_),'site %x'%lr,ch[:3])
