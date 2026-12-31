"""tr1.py snap [frames]: all ray traces (5f0c58) of server frames and user commands: callers, start, end, mask, cost (model), result"""
import sys; sys.path.insert(0,'@BO3@/build/wf1/r2_server'); import sv, collections, struct, cmpsv
snap=sys.argv[1]; m=sv.mk(snap); MS=3192e3; f3=lambda a: struct.unpack('>3f',m.read(a,12)); L=[]; D=[]
m.option('mode',2); m.costs('game'); m.option('coldcache')
def cyc(): return m.regs.cyc if hasattr(m.regs,'cyc') else 0
def enter(m):
    r=[x&0xffffffff for x in m.regs.r[3:11]]; L.append((r,f3(r[1]),f3(r[2]),['%x'%x for x in m.chain(m.regs)[1:9]])); return 'original'
P=collections.Counter()
def pose(m): P[len(L)]+=1; return 'original'
m.hook(0x5f0c58,py=enter,log=False); m.hook(0x631bbc,py=pose,log=False)
for n,r in cmpsv.steps(m,snap):
    print('==',n,r.n,'%.3f ms'%(r.cyc/MS),r.stop)
    for i,(r_,a,b,ch) in enumerate(L): print('   (%.1f %.1f %.1f) -> (%.1f %.1f %.1f)'%(a+b),'mask %x skip %x'%(r_[5],r_[4]),' '.join(ch),'poses',P[i+1])
    print('   poses before the first ray',P[0]); L.clear(); P.clear()
