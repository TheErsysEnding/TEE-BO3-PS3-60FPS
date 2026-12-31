"""cand.py [max functions below] [min ms]: functions of the main thread by sampled awake time (fire / calm), with the number of functions seen below them in the model (second picture): where one new function without calls can bring something"""
import sys, collections, json; sys.path.insert(0,'@BO3@/src'); A=sys.argv[1:]; sys.argv=['prof.py','x','main']
import numpy as np, prof
mx=int(A[0]) if A else 8; mn=float(A[1]) if len(A)>1 else .08
def times(name):
    J=json.load(open(prof.D+name+'.prj')); nt=len(J['threads']); pw=J.get('words',14); R=prof.load(name,nt,pw); k=J['frame_ms']/len(R)
    th=J['threads'].index('main'); T=R[:,4+pw*th:4+pw*th+pw].astype(np.int64); wt=T[:,0]>>31!=0; T[:,0]&=0x7fffffff
    I=collections.Counter(); S=collections.Counter(); B=collections.defaultdict(collections.Counter); P=collections.defaultdict(collections.Counter)
    for r,w in zip(T,wt):
        if w: continue
        c=prof.chain(r); S[c[0]]+=k; seen=set()
        for q,f in enumerate(c):
            if f in seen: continue
            seen.add(f); I[f]+=k
            for g in set(c[:q]): B[f][g]+=k
            P[f][c[q+1] if q+1<len(c) else 0]+=k
    return I,S,B,P
F=times('v20_1'); C=times('v20_0')
R=np.load('@BO3@/build/wf1/r2_server/redm1_fire.npy'); ids={int(x):i for i,x in enumerate(R['id'])}; PP=[ids.get(int(p),-1) for p in R['parent']]; FN=[int(x) for x in R['fn']]; D=collections.defaultdict(set); K=collections.Counter(FN); IN=collections.Counter()
for i in range(len(R)):
    j=PP[i]
    while j>=0:
        if FN[j]!=FN[i]: D[FN[j]].add(FN[i])
        j=PP[j]
L=[]
for f in set(F[0])|set(C[0]):
    t=(F[0][f]+C[0][f])/2; n=len(D[f]) if f in K else -1; ns=len(set(F[2][f])|set(C[2][f]))
    if t>=mn and max(n,ns)<=mx: L.append((t,f,n,ns))
for t,f,n,ns in sorted(L,reverse=True): print('%.3f/%.3f self %.3f/%.3f  %x  calls %d below model %d samples %d: %s | from %s'%(F[0][f],C[0][f],F[1][f],C[1][f],f,K[f],n,ns,' '.join('%x %.2f'%(g,x) for g,x in (F[2][f]+C[2][f]).most_common(5)),' '.join('%x %.2f'%(g,x) for g,x in (F[3][f]+C[3][f]).most_common(3))))
