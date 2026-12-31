"""shot4.py snap: cost model profile of commands with shots (1st: hits a zombie at once, 2nd: goes through)"""
import sys; sys.path.insert(0,'@BO3@/build/wf1/r2_server'); import sv, collections, struct; from shot import *
snap=sys.argv[1]; m,cl=setup(snap); g=m.r32(0x17bb2e8+468); lt=m.r32(0x1744a00+2412); m.w32(g+4,lt-30); T=lt-30; MS=3192e3
m.costs('game'); m.option('mode',2); m.option('coldcache')
for fr in range(2):
    r=m.call(0x328340,lt+50*(fr+1),limit=10**8,check=False); print('server frame',r.n,r.cyc/MS)
    for j in range(2):
        m.clearprofile(); T+=25; m.w32(cl+19548,T); r=m.call(0x2aa9f8,0,limit=10**8,check=False); print('== cmd',r.n,m.where(r)[:60],'%.3f ms'%(r.cyc/MS)); F=m.profile().functions()
        for x in sorted(F,key=lambda x:-x[6])[:int(sys.argv[2]) if len(sys.argv)>2 else 60]: print('%8.3f %8d %7d %8.3f  %s'%(x[2]/MS,x[1],x[4],x[6]/MS,m.name(x[0])))
