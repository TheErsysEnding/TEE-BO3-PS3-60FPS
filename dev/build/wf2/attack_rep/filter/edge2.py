"""edge2.py [frame2|frame3] [n] : like edgefit.py, but the edge smoothing written out in numpy with all values in between, for the search of the chip's filter"""
import sys,os; os.environ['OPENBLAS_NUM_THREADS']='1'; A=sys.argv[1:]; sys.argv=['x']+[a for a in A if a.startswith('frame')]+['1000']
sys.path.insert(0,'@BO3@/build/wf2/attack_rep/filter'); import edgefit as E, numpy as np, pbsets
src,dst=E.src,E.dst; W,H=960,720; S=E.S; f32=np.float32; f16=np.float16
def h(v,mode='near'):
    """into a 16 bit register"""
    v=np.asarray(v,np.float64)
    if mode=='exact': return v
    y=v.astype(f16).astype(np.float64)
    if mode=='cut': b=np.abs(y)>np.abs(v); y=np.where(b,np.nextafter(y.astype(f16),f16(0)).astype(np.float64),y)
    return y
def bi(cx,cy,wb,wt,rf):
    px=cx*W-.5; py=cy*H-.5; px=E.quant(px,wb,wt); py=E.quant(py,wb,wt); ix=np.floor(px).astype(int); iy=np.floor(py).astype(int); fx=(px-ix)[:,None]; fy=(py-iy)[:,None]
    X0,X1=np.clip(ix,0,W-1),np.clip(ix+1,0,W-1); Y0,Y1=np.clip(iy,0,H-1),np.clip(iy+1,0,H-1); return rf((S[Y0,X0]*(1-fx)+S[Y0,X1]*fx)*(1-fy)+(S[Y1,X0]*(1-fx)+S[Y1,X1]*fx)*fy)/255
RF={'exact':lambda v:v,'8':lambda v:np.floor(v+.5),'8cut':np.floor,'9':lambda v:np.floor(v*2+.5)/2,'10':lambda v:np.floor(v*4+.5)/4,'12':lambda v:np.floor(v*16+.5)/16}
def smooth(x,y,wb=8,wt=0,rf='exact',mode='near',cl=None):
    """x, y = pixels -> dict of values; colours 0..1"""
    t=lambda cx,cy:h(bi(cx,cy,wb,wt,RF[rf]),mode); X,Y=(x+.5)/W,(y+.5)/H; dx,dy=.5/W,.5/H; f=lambda v:np.asarray(v,f32).astype(np.float64); X,Y=f(X),f(Y)
    ne=h(t(X+dx,Y-dy)[:,3]+1/512,mode); sw=t(X-dx,Y+dy)[:,3]; nw=t(X-dx,Y-dy)[:,3]; se=t(X+dx,Y+dy)[:,3]; a=h(sw-ne,mode); u=h(-nw+a,mode); w=h(nw+a,mode); w=h(w-se,mode); z=h(se+u,mode); q=h(z*z+w*w,mode)
    with np.errstate(all='ignore'): d1=np.stack([z,w])/np.sqrt(q); d1=h(np.where(np.isfinite(d1),d1,0),mode); m=h(np.minimum(abs(d1[0]),abs(d1[1]))*8,mode); d2=d1/m; d2=np.nan_to_num(d2,nan=0,posinf=1e9,neginf=-1e9)
    d2=np.clip(np.floor(d2*1024)/1024,-2,2-1/1024); a_=(pbsets.A_,pbsets.B_); c_=(pbsets.C_,pbsets.D_)
    n1=t(f(X-d1[0]*a_[0]),f(Y-d1[1]*a_[1])); p1=t(f(X+d1[0]*a_[0]),f(Y+d1[1]*a_[1])); n2=t(f(X-d2[0]*c_[0]),f(Y-d2[1]*c_[1])); p2=t(f(X+d2[0]*c_[0]),f(Y+d2[1]*c_[1]))
    two=h((n1+p1)/2,mode); b=h((n2+p2)/2,mode); four=h((two+b)/2,mode); c=h(S[y,x]/255,mode); lo=np.minimum(np.minimum(ne,se),np.minimum(nw,sw)); hi=np.maximum(np.maximum(ne,se),np.maximum(nw,sw))
    rng=h((np.maximum(hi,c[:,3])-np.minimum(lo,c[:,3]))*4,mode); flat=rng<hi; use2=(four[:,3]<lo)|(four[:,3]>hi); o=np.where(flat[:,None],c,np.where(use2[:,None],two,four)); return dict(o=o,c=c,two=two,four=four,flat=flat,use2=use2,rng=rng,hi=hi,d1=d1,d2=d2,taps=(n1,p1,n2,p2))
if __name__=='__main__':
    n=int(next((a for a in A if a.isdigit()),60000)); R=np.random.default_rng(1); yy,xx=np.mgrid[6:H-6,6:W-6]; k=R.permutation(yy.size)[:n]; y,x=yy.ravel()[k],xx.ravel()[k]; want=dst[y,x,1:].astype(int); r8=lambda v:np.floor(np.clip(v,0,1)*255+.5).astype(int)
    print('all pixels: chip changed the pixel: %.4f'%(want!=src[y,x,1:]).any(1).mean())
    for mode in ('near','cut'):
        for rf in ('exact','12','10','9','8','8cut'):
            for wb,wt in ((8,0),(8,1)):
                q=smooth(x,y,wb,wt,rf,mode); g=r8(q['o'][:,:3]); e=np.abs(g-want).max(1); ch=~q['flat']; print('%-5s result %-5s weights %d %s: pixels equal %.4f, off by > 1 %.4f; not flat %.4f: equal %.4f, off by > 1 %.4f'%(mode,rf,wb,'cut' if wt else 'rnd',(e==0).mean(),(e>1).mean(),ch.mean(),(e[ch]==0).mean(),(e[ch]>1).mean()),flush=True)
