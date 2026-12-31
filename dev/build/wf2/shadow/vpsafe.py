"""vpsafe.py snap: which vertex programs of a memory picture may be used with fixed lists? Same rule as cut.c: only MOV MUL ADD MAD DP3 DPH DP4, no scalar unit, no condition, no indexed constant,
constants only 372..379 and 392, inputs only 0 and 8. For all that pass: calculate the position of random corners and compare with the normal placement (proof that the rule finds only such programs)"""
import sys; A=sys.argv[1:]; sys.argv=['x']; sys.path[:0]=['@BO3@/build/wf2/vp']; from vplib import *; from scanall import findall; from vpx import decode,text; import numpy as np
OK=(0,1,2,3,4,5,6,7)
def safe(W):
    for w in W:
        d0,d1,d2,d3=w; vo=d1>>22&31; so=d1>>27&31
        if so or vo not in OK: return 'op %d/%d'%(vo,so)
        if d0>>13&1 or d0>>14&1 or d0>>29&1: return 'condition'
        if d3>>1&1: return 'indexed'
        if d0>>26&1 : return 'sat'
        raw=[(d1&255)<<9|d2>>23, d2>>6&0x1ffff, (d2&63)<<11|d3>>21]; use=[0,1,2] if vo==4 else [0,2] if vo==3 else [0] if vo==1 else [0,1] if vo else []
        for k in use:
            t=raw[k]&3
            if t==3 and not (372<=(d1>>12&1023)<=379 or (d1>>12&1023)==392): return 'const %d'%(d1>>12&1023)
            if t==2 and (d1>>8&15) not in (0,8): return 'input %d'%(d1>>8&15)
            if t==0: return 'type 0'
    return None
def run(W,C,V):
    """C: {index: (4 floats)}, V: {input: (4,n)} -> HPOS"""
    n=V[0].shape[1]; R=np.zeros((64,4,n),np.float32); H=np.zeros((4,n),np.float32); f=np.float32
    for w in W:
        i=decode(w)
        if not i.vo: continue
        def S(k):
            q=i.src[k]; v=R[q.r] if q.t=='R' else V[q.r] if q.t=='v' else np.repeat(np.array(C[q.r],f)[:,None],n,1); v=v[list(q.sw)]; v=abs(v) if q.ab else v; return -v if q.neg else v
        o=i.vo
        if o=='MOV': r=S(0)
        elif o=='MUL': r=S(0)*S(1)
        elif o=='ADD': r=S(0)+S(2)
        elif o=='MAD': r=S(0)*S(1)+S(2)
        else:
            a,b=S(0),S(1); k=3 if o in('DP3','DPH') else 4; r=(a[:k]*b[:k]).sum(0)+(b[3] if o=='DPH' else 0); r=np.repeat(r[None],4,0)
        for c in range(4):
            if i.vm>>c&1:
                if i.vd is not None: R[i.vd][c]=r[c]
                if i.out==0 and i.vout: H[c]=r[c]
    return H
if __name__=='__main__':
    s=Mem().snap(A[0]); P=findall(s); g=np.random.default_rng(1); cnt=collections.Counter(); print(len(P),'programs')
    for a,p in sorted(P.items()):
        q=safe(p[0]); cnt[(q or 'SAFE').split()[0]]+=1
        if q: continue
        C={k:tuple(g.normal(size=4)) for k in range(372,380)}; C[392]=tuple(g.normal(size=4)); V={0:g.normal(size=(4,64)).astype(np.float32),8:g.normal(size=(4,64)).astype(np.float32)}; V[0][3]=1
        H=run(p[0],C,V); c=lambda k: np.array(C[k])[:,None]; P0=V[0][:3]*C[392][3]+c(392)[:3]; Wd=P0[0]*c(376)+P0[1]*c(377)+P0[2]*c(378)+c(379); N=Wd[0]*c(372)+Wd[1]*c(373)+Wd[2]*c(374)+c(375)
        N1=N-c(375)+Wd[3]*c(375); outs=sorted({decode(w).out for w in p[0] if decode(w).out is not None}); own=len(p[1])
        print('%x'%a,len(p[0]),'instructions, own constants',own,'outputs',outs,'error with w=1: %.2g, with w of the object: %.2g'%(abs(H-N).max(),abs(H-N1).max()))
    print(cnt)
