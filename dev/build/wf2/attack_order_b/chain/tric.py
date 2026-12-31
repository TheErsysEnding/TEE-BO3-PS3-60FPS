"""tric.py rec stat.json [step]: how much vertex work of the figures disappears when triangles that show nothing are left out of the index lists.
Transforms are counted with a first-in first-out store of 24 finished vertices (like the simulator)."""
import sys, collections; sys.path.insert(0,'@BO3@/build/wf2/attack_order_b/chain'); from hid import *
import numba
@numba.njit
def fifo(I,n=24):
    last=np.full(65536,-100000,np.int64); c=0
    for v in I:
        if c-last[v]>=n or last[v]<0: last[v]=c; c+=1
    return c
def view(d,I):
    """window positions of the vertices I: x, y (pixels), w, and the camera relative world positions"""
    W=sm.world(d,I)
    if W is None: return None
    C=sm.clip(d,W); return W,C
def classes(d):
    I=sm.indices(d)
    if I is None or len(I)%3: return None
    U,inv=np.unique(I,return_inverse=True)
    if U.max()>20000: return None
    r=view(d,U)
    if r is None: return None
    W,C=r; T=inv.reshape(-1,3); W=W.astype(np.float64); a,b,c=W[T[:,0]],W[T[:,1]],W[T[:,2]]; det=(np.cross(b-a,c-a)*a).sum(1)
    C=C.astype(np.float64); x,y,w=C[:,0],C[:,1],C[:,3]; out=np.zeros(len(T),bool)
    for q in (x>w,x<-w,y>w,y<-w,w<=0): out|=q[T].all(1)
    near=(w<=.01)[T].any(1); X=(x/np.where(w>0,w,1)*480+480)[T]; Y=(-y/np.where(w>0,w,1)*360+360)[T]
    x0=np.ceil(X.min(1)-.5-1/16); x1=np.floor(X.max(1)-.5+1/16); y0=np.ceil(Y.min(1)-.5-1/16); y1=np.floor(Y.max(1)-.5+1/16); small=~near&((x0>x1)|(y0>y1))
    return I.reshape(-1,3),det,out,small,near,len(U)
if __name__=='__main__':
    rec,js=sys.argv[1:3]; st=int(sys.argv[3]) if len(sys.argv)>3 else 15; m,L,eye=table(rec,js); S=[d for d in L if d.step==st and d.k=='SKIN']; tot=collections.Counter(); R=[]
    for d in S:
        n=sum(q for f,q in d.R); tot['all tris']+=n//3; r=classes(d)
        if r is None: tot['no data draws']+=1; continue
        I,det,out,small,near,nu=r; vi=d.t['vpinst'] if d.t else 0; tot['draws']+=1; tot['tris']+=len(I); tot['verts']+=nu
        for nm,keep in (('org',np.ones(len(I),bool)),('pos',det>0),('neg',det<0)):
            for nn,k2 in (('',keep),('+scr',keep&~out),('+scr+small',keep&~out&~small)):
                t=fifo(I[k2].reshape(-1)); tot['T '+nm+nn]+=len(I[k2]); tot['V '+nm+nn]+=t; tot['ms '+nm+nn]+=t*vi/4e6
        R.append((d.no,len(I),nu,int((det>0).sum()),int((det<0).sum()),int(out.sum()),int(small.sum()),d.t and (d.t['tri'],d.t['cull'],d.t['empty'],d.t['drawn'],d.t['vp24'])))
    for k,v in tot.items(): print('%-16s %s'%(k,('%.3f'%v if isinstance(v,float) else v)))
    for r in R[:12]: print(r)
