"""shsave.py rec: figure draws of the shadow maps: corners and triangles before / after leaving out back sides and triangles outside of the map (a), and also those between the texel centres (b)"""
import os; os.environ.setdefault('OPENBLAS_NUM_THREADS','1')
import sys; sys.path.insert(0,'@BO3@/build/wf2/attack_order_b/chain'); rec=sys.argv[1]
from surf import *; from tric import fifo
m,L,eye=table(rec,'../sim/stat.json' if rec=='frame2' else '../sim/stat3.json'); T={8:np.zeros(8),9:np.zeros(8)}
S=[d for d in L if d.step in (8,9) and d.k=='SKIN']; big=[d for d in S if sm.world(d,np.unique(sm.indices(d).reshape(-1))) is None]; texbones(m,big)
for d in S:
    I=sm.indices(d).reshape(-1); U,inv=np.unique(I,return_inverse=True); W=world2(d,U); c=np.frombuffer(d.C.astype('>u4').tobytes(),'>f4').astype(np.float64).reshape(512,4); P=W.astype(float)
    H=np.stack([P[:,0]*c[372,q]+P[:,1]*c[373,q]+P[:,2]*c[374,q]+c[375,q] for q in range(4)],1); half=512 if d.step==8 else 256; w=H[:,3]; T3=inv.reshape(-1,3); t=T3
    out=np.zeros(len(t),bool)
    for v in (H[:,0]>w*(1+1/half),H[:,0]<-w*(1+1/half),H[:,1]>w*(1+1/half),H[:,1]<-w*(1+1/half),H[:,2]>w,H[:,2]<0*w): out|=v[t].all(1)
    x=H[:,0]/w*half+half; y=-H[:,1]/w*half+half; ar=(x[t[:,1]]-x[t[:,0]])*(y[t[:,2]]-y[t[:,0]])-(y[t[:,1]]-y[t[:,0]])*(x[t[:,2]]-x[t[:,0]]); front=(w[t]>1e-3).all(1)
    e=2*.07*(abs(x[t[:,1]]-x[t[:,0]])+abs(y[t[:,1]]-y[t[:,0]])+abs(x[t[:,2]]-x[t[:,0]])+abs(y[t[:,2]]-y[t[:,0]]))+.04
    back=front&(ar<-e) if d.step==8 or True else front&(ar>e)
    ts=np.ceil(x[t].min(1)-.5-.07)>np.floor(x[t].max(1)-.5+.07); ts|=np.ceil(y[t].min(1)-.5-.07)>np.floor(y[t].max(1)-.5+.07); ts&=front
    ka=~(out|back); kb=~(out|back|ts); R=I.reshape(-1,3)
    q=[1,len(R),fifo(I),ka.sum(),fifo(R[ka].reshape(-1)) if ka.any() else 0,kb.sum(),fifo(R[kb].reshape(-1)) if kb.any() else 0,ka.sum()==0]; T[d.step]+=q
    print('step',d.step,'no',d.no,'tri %d corners %d | (a) %d %d | (b) %d %d'%tuple(q[1:7]),'outside',int(out.sum()),'back +/-',int((ar<0).sum()),int((ar>0).sum()))
for s in T: print(rec,'step',s,'draws %d triangles %d corners %d | (a) %d %d | (b) %d %d | draws gone %d'%tuple(T[s]))
