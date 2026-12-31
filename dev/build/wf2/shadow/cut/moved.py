"""moved.py: which casters of the lamps and of the sun maps stand somewhere else in another recording of the same session (frame2 and frame3), or are there in one recording only?"""
import os,sys,collections; os.environ.setdefault('OPENBLAS_NUM_THREADS','1'); sys.path.insert(0,'@BO3@/build/wf2/shadow'); from sm import *
T={}
for rec in ('frame2','frame3'):
    m=M(rec); K=collections.defaultdict(list)
    for o in draws(m,(8,9)):
        if isinstance(o,tuple) or not o.prim or o.prim!=5: continue
        g=o.G; n=sum(c for f,c in o.R); sx,sy=g[0x8c0]&0xffff,g[0x8c4]&0xffff; rot=np.frombuffer(o.C[376:380].astype('>u4').tobytes(),'>f4').reshape(4,4); off=np.frombuffer(o.C[392].astype('>u4').tobytes(),'>f4')
        K[(o.step,sx,sy,(g.get(0x181c,0)&0x7fffffff)+2*o.R[0][0],n)].append((rot.copy(),off.copy(),o.vp))
    T[rec]=K; print(rec,'%d different draws'%len(K),collections.Counter((k[0],k[1],k[2]) for k in K for _ in K[k]))
a,b=T['frame2'],T['frame3']; both=set(a)&set(b)
def pos(e): return [round(float(x),3) for x in e[0][:3,3]] if abs(e[0][3,3]-1)<1e-6 else [round(float(x),3) for x in e[0][3,:3]]
print('only in frame2:',collections.Counter((k[0],k[1],k[2]) for k in a if k not in b)); print('only in frame3:',collections.Counter((k[0],k[1],k[2]) for k in b if k not in a))
print('one matrix of a draw:'); k=next(iter(both)); print(k,a[k][0][0],a[k][0][1])
R=[]
for k in both:
    A=sorted(e[0].tobytes()+e[1].tobytes() for e in a[k]); B=sorted(e[0].tobytes()+e[1].tobytes() for e in b[k])
    if A!=B: R.append((k,len(a[k]),len(b[k]),max(float(np.abs(x[0]-y[0]).max()) for x,y in zip(a[k],b[k]))))
print('in both, placement not the same in every bit:',len(R),collections.Counter((r[0][0],r[0][1],r[0][2]) for r in R))
for r in sorted(R,key=lambda r:(r[0][0]!=9,-r[3]))[:30]: print(r)
