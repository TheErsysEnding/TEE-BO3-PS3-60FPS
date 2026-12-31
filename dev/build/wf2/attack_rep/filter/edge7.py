import sys,os,itertools,time; os.environ['OPENBLAS_NUM_THREADS']='1'; rec=(sys.argv[1:]+['frame2'])[0]; sys.argv=['x',rec,'1000']; sys.path.insert(0,'.')
import edge2 as G, numpy as np, pbsets; W,H=960,720
yy,xx=np.mgrid[6:714,6:954]; y,x=yy.ravel(),xx.ravel(); st=np.random.default_rng(0).permutation(len(x))[:60000]; y,x=y[st],x[st]
q=G.smooth(x,y,None,0,'exact','exact'); far=q['rng']>q['hi']*1.1+.01; y,x=y[far],x[far]; want=G.dst[y,x,1:].astype(int); S=G.S; h=G.h; f=lambda v:np.asarray(v,np.float32).astype(np.float64)
RF=dict(G.RF); RF.update({'9cut':lambda v:np.floor(v*2)/2,'10cut':lambda v:np.floor(v*4)/4,'7':lambda v:np.floor(v/2+.5)*2,'12cut':lambda v:np.floor(v*16)/16})
def sm(wb,wt,rc,rt,mode,fin,wc=None):
    t=lambda cx,cy,rf,w=None:h(G.bi(cx,cy,wb if w is None else w,wt,RF[rf]),mode); X,Y=f((x+.5)/W),f((y+.5)/H); dx,dy=.5/W,.5/H
    ne=h(t(X+dx,Y-dy,rc)[:,3]+1/512,mode); sw=t(X-dx,Y+dy,rc)[:,3]; nw=t(X-dx,Y-dy,rc)[:,3]; se=t(X+dx,Y+dy,rc)[:,3]; a=h(sw-ne,mode); u=h(-nw+a,mode); w=h(h(nw+a,mode)-se,mode); z=h(se+u,mode); q=h(z*z+w*w,mode)
    with np.errstate(all='ignore'): d1=np.stack([z,w])/np.sqrt(q); d1=h(np.where(np.isfinite(d1),d1,0),mode); m=h(np.minimum(abs(d1[0]),abs(d1[1]))*8,mode); d2=np.nan_to_num(d1/m,nan=0,posinf=1e9,neginf=-1e9)
    d2=np.clip(np.floor(d2*1024)/1024,-2,2-1/1024); a_=(pbsets.A_,pbsets.B_); c_=(pbsets.C_,pbsets.D_)
    n1=t(f(X-d1[0]*a_[0]),f(Y-d1[1]*a_[1]),rt); p1=t(f(X+d1[0]*a_[0]),f(Y+d1[1]*a_[1]),rt); n2=t(f(X-d2[0]*c_[0]),f(Y-d2[1]*c_[1]),rt); p2=t(f(X+d2[0]*c_[0]),f(Y+d2[1]*c_[1]),rt)
    two=h((n1+p1)/2,mode); b=h((n2+p2)/2,mode); four=h((two+b)/2,mode); lo=np.minimum(np.minimum(ne,se),np.minimum(nw,sw)); hi=np.maximum(np.maximum(ne,se),np.maximum(nw,sw)); use2=(four[:,3]<lo)|(four[:,3]>hi)
    o=np.where(use2[:,None],two,four)[:,:3]*255; return np.floor(o+fin).astype(int)
if __name__=='__main__':
    print(len(x),'pixels'); R=[]; t0=time.time()
    for wb,wt in ((8,0),(8,1),(5,0),(5,1)):
        for rc in ('exact','8','8cut','9cut'):
            for rt in ('exact','8','8cut','9cut'):
                for mode in ('cut',):
                    for fin in (.5,.4,.3):
                        if time.time()-t0>95: continue
                        g=sm(wb,wt,rc,rt,mode,fin); R.append(((g==want).mean(),(g==want).all(1).mean(),(wb,wt,rc,rt,mode,fin)))
    for r in sorted(R,reverse=True)[:14]: print('%.4f %.4f'%r[:2],r[2])
    print(len(R),'tried')
