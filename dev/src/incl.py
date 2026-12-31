"""incl.py fn[,fn] name ...: time of functions with everything below them, for every thread (ms per picture, in brackets asleep)"""
import sys,json; sys.path.insert(0,'@BO3@/src'); A=sys.argv[1:]; sys.argv=['x']
import prof
F=[int(x,16) for x in A[0].split(',')]
for N in A[1:]:
    J=json.load(open(prof.D+N+'.prj')); nt=len(J['threads']); per=J.get('words',14); R=prof.load(N,nt,per); k=J['frame_ms']/len(R); print('%s %.1f ms'%(N,J['frame_ms']))
    for t,T in enumerate(J['threads']):
        C={f:[0,0] for f in F}
        for row in R[:,4+per*t:4+per*t+per]:
            z=int(row[0])>>31; row=row.copy(); row[0]&=0x7fffffff; c=set(prof.chain(row))
            for f in F:
                if f in c: C[f][z]+=k
        if any(sum(v)>.02 for v in C.values()): print('  %-8s'%T+'  '.join('%x %.2f (%.2f)'%(f,sum(C[f]),C[f][1]) for f in F))
