"""rtree.py snap root [min ms] [depth]: call tree below a function out of redun_<snap>.npy (one server frame in the model), equal ways added up: calls, inclusive ms, ms without the shown children"""
import sys, os, collections; os.environ['OPENBLAS_NUM_THREADS']='1'; import numpy as np, json
snap,root=sys.argv[1],int(sys.argv[2],16); mn=float(sys.argv[3]) if len(sys.argv)>3 else .02; dp=int(sys.argv[4]) if len(sys.argv)>4 else 12
R=np.load('@BO3@/build/wf1/r2_server/%s_%s.npy'%(os.environ.get('RED','redm0'),snap)); MS=3192e3; ids={int(x):i for i,x in enumerate(R['id'])}; P=[ids.get(int(p),-1) for p in R['parent']]; F=R['fn']; C=R['c']/MS; N=R['n']
J=json.load(open('@BO3@/build/patch/zm_t35s.parts.json')); NM={}
for n,q in J['parts'].items():
    for k,v in (q.get('sym') or {}).items(): NM.setdefault(int(v,16) if isinstance(v,str) else v,n.split('_')[-1]+':'+k.lstrip('.'))
kids=collections.defaultdict(list)
for i,p in enumerate(P): kids[p].append(i)
def show(I,d):
    c=sum(C[i] for i in I); K=collections.defaultdict(list)
    for i in I:
        for j in kids[i]: K[int(F[j])].append(j)
    s=c-sum(C[j] for v in K.values() for j in v); print('%s%7.3f ms %6d x %8d instr own %6.3f  %x %s'%('  '*d,c,len(I),sum(int(N[i]) for i in I),s,int(F[I[0]]),NM.get(int(F[I[0]]),'')))
    if d<dp:
        for f,v in sorted(K.items(),key=lambda x:-sum(C[j] for j in x[1])):
            if sum(C[j] for j in v)>=mn: show(v,d+1)
show([i for i in range(len(R)) if F[i]==root and (P[i]<0 or True)],0)
