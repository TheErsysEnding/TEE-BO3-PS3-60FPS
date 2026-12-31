"""t7.py snap fn..: causes of the time of functions, in server frames and in commands with shots"""
import sys; sys.path.insert(0,'@BO3@/build/wf1/r2_server'); import sv, collections, cmpsv
snap=sys.argv[1]; m=sv.mk(snap); m.costs('game'); m.option('mode',2); m.option('coldcache'); MS=3192e3; FN=[int(x,16) for x in sys.argv[2:]]
for n,r in cmpsv.steps(m,snap):
    p=m.profile(); F={x[0]:x for x in p.functions()}
    print('==',n,r.n,'%.3f ms'%(r.cyc/MS))
    for f in FN:
        if f not in F: continue
        x=F[f]; c=p.causes(f); print('  %x own %.3f incl %.3f ms calls %d instr %d (%.0f cycles, %.0f instr per call) %s'%(f,x[2]/MS,x[6]/MS,x[4],x[1],x[2]/max(1,x[4]),x[1]/max(1,x[4]),' '.join('%s %.0f%%'%(k,100*v/x[2]) for k,v in list(c.items())[:7])))
    m.clearprofile()
