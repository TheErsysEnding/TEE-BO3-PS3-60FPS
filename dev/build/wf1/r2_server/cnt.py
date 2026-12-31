"""cnt.py snap fn fn ..: how often functions are called in every step"""
import sys; sys.path.insert(0,'@BO3@/build/wf1/r2_server'); import sv, collections, cmpsv
snap=sys.argv[1]; F=[int(x,16) for x in sys.argv[2:]]; m=sv.mk(snap); m.option('mode',1)
for n,r in cmpsv.steps(m,snap):
    p=m.profile(); print('%-16s %8d'%(n,r.n),' '.join('%x:%d'%(f,p.fns.get(f,(0,))[0]) for f in F)); m.clearprofile()
