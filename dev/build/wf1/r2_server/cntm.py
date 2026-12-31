import sys; sys.path.insert(0,'@BO3@/build/wf1/r2_server'); import sv, collections, cmpsv
snap=sys.argv[1]; F=[int(x,16) for x in sys.argv[2:]]; m=sv.mk(snap,who='main'); m.option('mode',2); m.costs('game'); m.option('coldcache')
for n,r in cmpsv.steps(m,snap,who='main'):
    p=m.profile(); print('%-16s %8d'%(n,r.n),' '.join('%x:%d(%.3f)'%(f,p.fns.get(f,(0,))[0],p.fns.get(f,(0,0,0))[2]/3192e3) for f in F)); m.clearprofile()
