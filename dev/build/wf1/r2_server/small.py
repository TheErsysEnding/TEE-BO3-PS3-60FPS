"""small.py snap [min ms] [max functions below]: functions of the main thread's second picture whose whole subtree consists of few functions: candidates for one new function (model times), with calling function"""
import sys, os, collections, json; os.environ['OPENBLAS_NUM_THREADS']='1'; import numpy as np
snap=sys.argv[1]; mn=float(sys.argv[2]) if len(sys.argv)>2 else .04; mx=int(sys.argv[3]) if len(sys.argv)>3 else 6
R=np.load('@BO3@/build/wf1/r2_server/%s_%s.npy'%(os.environ.get('RED','redm1'),snap)); MS=3192e3; ids={int(x):i for i,x in enumerate(R['id'])}; P=[ids.get(int(p),-1) for p in R['parent']]; F=[int(x) for x in R['fn']]; C=R['c']/MS; N=R['n']
J=json.load(open('@BO3@/build/patch/zm_t35s.parts.json')); NM={}
for n,q in J['parts'].items():
    for k,v in (q.get('sym') or {}).items(): NM.setdefault(int(v,16) if isinstance(v,str) else v,n.split('_')[-1]+':'+k.lstrip('.'))
D=collections.defaultdict(set); T=collections.defaultdict(float); K=collections.Counter(); I=collections.Counter(); par=collections.defaultdict(collections.Counter)
for i in range(len(R)):
    j=P[i]; seen=set()
    while j>=0:
        if F[j]!=F[i]: D[F[j]].add(F[i])
        j=P[j]
    # inclusive only for the outermost one of its kind
    j=P[i]; o=True
    while j>=0:
        if F[j]==F[i]: o=False; break
        j=P[j]
    if o: T[F[i]]+=C[i]; K[F[i]]+=1; I[F[i]]+=int(N[i]); par[F[i]][F[P[i]] if P[i]>=0 else 0]+=C[i]
L=[(T[f],f) for f in T if T[f]>=mn and len(D[f])<=mx]; print(snap,len(L),'functions')
for t,f in sorted(L,reverse=True)[:90]: print('%7.3f ms %5d x %8d instr/call %7.0f  %x %-22s below: %s | from %s'%(t,K[f],I[f],I[f]/K[f],f,NM.get(f,''),' '.join('%x'%x for x in sorted(D[f])),' '.join('%x %.3f'%(a,b) for a,b in par[f].most_common(3))))
