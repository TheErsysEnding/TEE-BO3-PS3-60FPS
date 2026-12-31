"""ocnt.py rec stat.json: the exact rules of the culling program (without the test for pixel centres) in floating point on the PC: how many triangles / transforms stay, weights per vertex"""
import sys, collections; sys.path.insert(0,'@BO3@/build/wf2/attack_order_b/chain'); from surf import *; from tric import *
def keep(d, marg=0.1, add=0.02, small=False, near=1.0):
    I=sm.indices(d); U,inv=np.unique(I,return_inverse=True); W=world2(d,U)
    if W is None: return None
    C=sm.clip(d,W).astype(np.float64); T=inv.reshape(-1,3); x,y,w=C[:,0],C[:,1],C[:,3]; e=1+1/480; f=1+1/360
    code=(x>e*w+.01)*1|(-x>e*w+.01)*2|(y>f*w+.01)*4|(-y>f*w+.01)*8|(w<0)*16|(w>=near)*256
    ww=np.where(w>=near,w,1); X=x/ww*480; Y=-y/ww*360; A=code[T].astype(np.int64); a=A[:,0]&A[:,1]&A[:,2]
    dx1,dy1=X[T[:,1]]-X[T[:,0]],Y[T[:,1]]-Y[T[:,0]]; dx2,dy2=X[T[:,2]]-X[T[:,0]],Y[T[:,2]]-Y[T[:,0]]; ar=dx1*dy2-dy1*dx2; s=abs(dx1)+abs(dy1)+abs(dx2)+abs(dy2)
    out=(a&31)!=0; back=((a&256)!=0)&(ar*SGN>marg*s+add); k=~out&~back
    if small:
        XX=(X+480)[T]; YY=(Y+360)[T]; q=1/8; sm_=((a&256)!=0)&((np.ceil(XX.min(1)-.5-q)>np.floor(XX.max(1)-.5+q))|(np.ceil(YY.min(1)-.5-q)>np.floor(YY.max(1)-.5+q))); k&=~sm_
    return I.reshape(-1,3),k,out,back
SGN=1
if __name__=='__main__':
    rec,js=sys.argv[1:3]; m,L,eye=table(rec,js); S=[d for d in L if d.step==15 and d.k=='SKIN']; tot=collections.Counter()
    # sign of the visible side
    r=classes(S[0])
    for d in S:
        r=classes(d); z=keep(d)
        if z is None: tot['none']+=1; print('no data',d.no,sum(c for f,c in d.R)//3); continue
        I,k,out,back=z; det=r[1]; ok=~r[2]&~r[4]
        tot['back&det>0']+=int((back&(det>0)&ok).sum()); tot['back&det<0']+=int((back&(det<0)&ok).sum())
    if tot['back&det>0']>tot['back&det<0']: SGN=-1
    print(dict(tot),'SGN',SGN); tot=collections.Counter()
    for d in S:
        if keep(d) is None: continue
        w=sm.attr(d,14,np.unique(sm.indices(d))); nz=(w>0).sum(1); 
        for q in range(1,5): tot['weights %d'%q]+=int((nz==q).sum())
        g=nz[:len(nz)//4*4].reshape(-1,4).max(1); 
        for q in range(1,5): tot['groups of 4 max %d'%q]+=int((g==q).sum())
        tot['w sorted']+=int((np.diff(w,axis=1)<=0).all(1).sum())
        for nm,a in (('m.1',dict()),('m.25',dict(marg=.25,add=.1)),('m.5',dict(marg=.5,add=.2)),('m.1 small',dict(small=True)),('m.25 small',dict(marg=.25,add=.1,small=True))):
            I,k,out,back=keep(d,**a); tot['tri '+nm]+=int(k.sum()); tot['vert '+nm]+=int(fifo(I[k].reshape(-1))) if k.any() else 0; tot['empty '+nm]+=int(not k.any())
        tot['all']+=len(I); tot['all vert']+=fifo(I.reshape(-1)); tot['draws']+=1; tot['unique']+=len(np.unique(I))
    for k,v in tot.items(): print('%-20s %d'%(k,v))
