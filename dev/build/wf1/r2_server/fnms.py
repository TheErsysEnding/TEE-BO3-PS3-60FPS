"""fnms.py recording fn..: ms per picture (self / inclusive, awake and asleep) of functions on every thread, with the calling chains (inclusive)"""
import sys, collections, json; sys.path.insert(0,'@BO3@/src'); A=sys.argv[1:]; sys.argv=['prof.py','x','main']
import numpy as np, prof
name=A[0]; J=json.load(open(prof.D+name+'.prj')); nt=len(J['threads']); pw=J.get('words',14); R=prof.load(name,nt,pw); k=J['frame_ms']/len(R); F=[int(x,16) for x in A[1:]]
TH={}
def chains(tn):
    if tn not in TH:
        th=J['threads'].index(tn); T=R[:,4+pw*th:4+pw*th+pw].astype(np.int64); wt=T[:,0]>>31!=0; T[:,0]&=0x7fffffff; TH[tn]=[(prof.chain(r),bool(w)) for r,w in zip(T,wt)]
    return TH[tn]
if __name__=='__main__':
    for f in F:
        print('== %x'%f)
        for tn in J['threads']:
            s=i=w=0; P=collections.Counter()
            for c,z in chains(tn):
                if f in c:
                    i+=1; w+=z; s+=c[0]==f and not z; q=c.index(f); P[' < '.join('%x'%x for x in c[q+1:q+5])]+=1
            if i: print('  %-7s incl %.3f self %.3f asleep %.3f ms |'%(tn,i*k,s*k,w*k),' ; '.join('%.3f %s'%(n*k,p) for p,n in P.most_common(5)))
