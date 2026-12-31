"""shot3.py snap: one server frame, then commands with shots: every trace with start, end, mask, result, instructions"""
import sys; sys.path.insert(0,'@BO3@/build/wf1/r2_server'); import sv, collections, struct; from shot import *
snap=sys.argv[1]; m,cl=setup(snap); g=m.r32(0x17bb2e8+468); L=[]
f3=lambda a: struct.unpack('>3f',m.read(a,12))
lt=m.r32(0x1744a00+2412); m.w32(g+4,lt-30); T=lt-30
def enter(m):
    r=[x&0xffffffff for x in m.regs.r[3:11]]; L.append([m.regs.n if hasattr(m.regs,'n') else 0,r,f3(r[1]),f3(r[2]),[m.name(x) for x in m.chain(m.regs)[1:7]]]); return 'original'
m.hook(0x5f0c58,py=enter,log=False)
for fr in range(2):
    L.clear(); r=m.call(0x328340,lt+50*(fr+1),limit=10**8,check=False); print('server frame',r.n,m.where(r)[:60])
    for x in L: print('   %s -> %s'%(tuple(round(v,2) for v in x[2]),tuple(round(v,2) for v in x[3])),' '.join('%x'%v for v in x[1]),x[4])
    for j in range(2):
        L.clear(); T+=25; m.w32(cl+19548,T); r=m.call(0x2aa9f8,0,limit=10**8,check=False); print('cmd',r.n,m.where(r)[:60])
        for x in L: print('   %s -> %s'%(tuple(round(v,2) for v in x[2]),tuple(round(v,2) for v in x[3])),' '.join('%x'%v for v in x[1]),x[4])
