import sys,os,time; os.environ['OPENBLAS_NUM_THREADS']='1'; rec=(sys.argv[1:]+['frame2'])[0]; sys.argv=['x',rec]; sys.path.insert(0,'.')
import edge7 as Q, numpy as np, pbsets; G=Q.G; W,H=960,720; h,f=Q.h,Q.f; x,y,want=Q.x,Q.y,Q.want; RF=Q.RF
P0=dict(wb=8,wt=1,rc='exact',rt='exact',mode='cut',fin=.5,sx=0.,sy=0.,cx=0.,cy=0.,kx=0.,ky=0.,a=1.,c=1.,bias=1/512,avg='cut',m2='cut')
def sm(p):
    g=lambda k:p[k]; mode=g('mode'); t=lambda cx,cy,rf:h(G.bi(cx,cy,g('wb'),g('wt'),RF[rf]),mode); X,Y=f((x+.5+g('sx'))/W),f((y+.5+g('sy'))/H); U,V=f((x+.5+g('cx'))/W),f((y+.5+g('cy'))/H); dx,dy=(.5+g('kx'))/W,(.5+g('ky'))/H; rc,rt=g('rc'),g('rt')
    ne=h(t(U+dx,V-dy,rc)[:,3]+g('bias'),mode); sw=t(U-dx,V+dy,rc)[:,3]; nw=t(U-dx,V-dy,rc)[:,3]; se=t(U+dx,V+dy,rc)[:,3]; a=h(sw-ne,mode); u=h(-nw+a,mode); w=h(h(nw+a,mode)-se,mode); z=h(se+u,mode); q=h(z*z+w*w,mode)
    with np.errstate(all='ignore'): d1=np.stack([z,w])/np.sqrt(q); d1=h(np.where(np.isfinite(d1),d1,0),mode); m=h(np.minimum(abs(d1[0]),abs(d1[1]))*8,mode); d2=np.nan_to_num(d1/m,nan=0,posinf=1e9,neginf=-1e9)
    d2=np.clip(np.floor(d2*1024)/1024 if g('m2')=='cut' else np.floor(d2*1024+.5)/1024,-2,2-1/1024); a_=(pbsets.A_*g('a'),pbsets.B_*g('a')); c_=(pbsets.C_*g('c'),pbsets.D_*g('c'))
    n1=t(f(X-d1[0]*a_[0]),f(Y-d1[1]*a_[1]),rt); p1=t(f(X+d1[0]*a_[0]),f(Y+d1[1]*a_[1]),rt); n2=t(f(X-d2[0]*c_[0]),f(Y-d2[1]*c_[1]),rt); p2=t(f(X+d2[0]*c_[0]),f(Y+d2[1]*c_[1]),rt); am=g('avg')
    two=h((n1+p1)/2,am); b=h((n2+p2)/2,am); four=h((two+b)/2,am); lo=np.minimum(np.minimum(ne,se),np.minimum(nw,sw)); hi=np.maximum(np.maximum(ne,se),np.maximum(nw,sw)); use2=(four[:,3]<lo)|(four[:,3]>hi)
    return np.where(use2[:,None],two,four)[:,:3]*255+g('fin')
def rate(p): g=np.floor(sm(p)).astype(int); return (g==want).mean()
if __name__=='__main__':
    p=dict(P0); best=rate(p); print('start %.4f'%best); t0=time.time()
    V=dict(sx=(-.03,-.015,-.008,-.004,.004,.008,.015,.03),sy=(-.03,-.015,-.008,-.004,.004,.008,.015,.03),cx=(-.03,-.015,-.008,-.004,.004,.008,.015,.03),cy=(-.03,-.015,-.008,-.004,.004,.008,.015,.03),kx=(-.02,-.01,.01,.02),ky=(-.02,-.01,.01,.02),a=(.97,.985,1.015,1.03),c=(.98,.99,1.01,1.02),fin=(.3,.35,.4,.45,.5,.55),wb=(4,5,6,7,9,None),wt=(0,1),rc=('8','8cut','9','9cut','10cut'),rt=('8','8cut','9','9cut','10cut'),mode=('near','exact'),avg=('near','exact'),m2=('near',),bias=(1/1024,1/256,0))
    for rnd in range(3):
        old=best
        for k in V:
            for v in V[k]:
                if time.time()-t0>100: break
                q=dict(p); q[k]=(p[k]+v) if k in ('sx','sy','cx','cy','kx','ky') and rnd else v; r=rate(q)
                if r>best+1e-4: best,p=r,q; print('%.4f %s=%s'%(best,k,q[k]),flush=True)
        if best==old: break
    print('best %.4f'%best,{k:v for k,v in p.items() if v!=P0[k]})
