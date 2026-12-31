"""vcheck.py rec: window position of every corner of the figures: real vertex program (picture simulator) against the bones formula of my reference"""
import sys; ARG=sys.argv[1:]; sys.path.insert(0,'@BO3@/build/wf2/attack_order_b/chain')
from surf import *
rec=ARG[0]; m,L,eye=table(rec,'../sim/stat.json' if rec=='frame2' else '../sim/stat3.json'); S={d.no:d for d in L if d.step==15 and d.k=='SKIN'}
NB={d.no:int(sm.attr(d,15,np.unique(sm.indices(d))).max())+1 for d in S.values()}; texbones(m,[d for d in S.values() if NB[d.no]>122])
b=np.fromfile('rsx/v%s.bin'%rec[-1],'<u4'); p=0; V={}
while p<len(b): no,n=b[p:p+2]; V[int(no)]=b[p+2:p+2+5*n].reshape(-1,5); p+=2+5*int(n)
worst=[]; tot=0; hist=collections.Counter()
for no,d in S.items():
    v=V[no]; o=np.argsort(v[:,0]); v=v[o]; U=v[:,0].astype(np.int64); f=v[:,1:].copy().view('<f4').astype(np.float64); W=world2(d,U)
    if W is None: print('no bones',no); continue
    C=sm.clip(d,W).astype(np.float64); w=C[:,3]; X=C[:,0]/w*480+480; Y=-C[:,1]/w*360+360; ok=w>1; e=np.hypot(X-f[:,0],Y-f[:,1])*ok; tot+=len(U); q=e>.02; 
    for t in (.001,.01,.05,.1,.5,2,10): hist[t]+=int((e>t).sum())
    if q.any(): worst.append((no,int(q.sum()),len(U),round(float(e.max()),2),hex(d.vp),U[np.argsort(-e)[:6]].tolist()))
print(rec,'corners',tot,'further away than (pixels)',dict(hist)); 
for x in worst[:30]: print(x)
