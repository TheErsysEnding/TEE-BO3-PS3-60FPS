# python hotspots.py profile thread fn [min ms]  - only the instructions which cost time, with the ones in front of them
import sys,re,json,collections
args=sys.argv[1:]; sys.argv=['x']; sys.path.insert(0,'@BO3@/src')
import prof,d, numpy as np
name,th,fn=args[0],args[1],int(args[2],16); lim=float(args[3]) if len(args)>3 else .012
J=json.load(open(prof.D+name+'.prj')); N=J['threads']; nt=len(N); pw=J.get('words',14); R=prof.load(name,nt,pw).astype(np.int64); k=J['frame_ms']/len(R)
i=N.index(th); T=R[:,4+pw*i]; run=T[(T>>31)==0]; C=collections.Counter(int(x) for x in run if prof.fstart(int(x))==fn)
print('== %x %s %.3f ms'%(fn,th,sum(C.values())*k))
for a in sorted(C):
    if C[a]*k<lim: continue
    # the time lands on the first instruction which has to wait for the load
    print('%.3f %x: '%(C[a]*k,a)+' | '.join('%s'%d.line(x) for x in range(a-20,a+8,4)))
