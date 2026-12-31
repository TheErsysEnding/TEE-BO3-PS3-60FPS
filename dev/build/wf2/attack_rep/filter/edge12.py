"""edge12.py : fine search around 'first along x, rounded to 8 bits, then along y, rounded to 8 bits': the two rounding constants, the bits of the weights, how 8 bit numbers become 16 bit numbers and how the mean is rounded"""
import sys,os,time; os.environ['OPENBLAS_NUM_THREADS']='1'; rec=(sys.argv[1:]+['frame2'])[0]; sys.argv=['x',rec]; sys.path.insert(0,'.')
import edge8 as K, numpy as np; Q,G=K.Q,K.G; S=G.S.astype(np.int64); W,H=960,720
sub=np.random.default_rng(1).permutation(len(K.x))[:3000]; K.x,K.y,K.want=K.x[sub],K.y[sub],K.want[sub]
P=dict(r1=127,r2=128,bx=8,by=8,ox=0.,oy=0.,conv='near',mode='cut',avg='cut',fin=.5,m2='cut',bias=1/512)
def bi(cx,cy,wb,wt,rf):
    p=bi.p; kx,ky=1<<p['bx'],1<<p['by']; px=np.floor((cx*W-.5)*kx+p['ox']).astype(np.int64); py=np.floor((cy*H-.5)*ky+p['oy']).astype(np.int64); ix=px//kx; iy=py//ky; fx=(px-ix*kx)[:,None]*(256//kx); fy=(py-iy*ky)[:,None]*(256//ky)
    X0,X1=np.clip(ix,0,W-1),np.clip(ix+1,0,W-1); Y0,Y1=np.clip(iy,0,H-1),np.clip(iy+1,0,H-1); t0=(S[Y0,X0]*(256-fx)+S[Y0,X1]*fx+p['r1'])>>8; t1=(S[Y1,X0]*(256-fx)+S[Y1,X1]*fx+p['r1'])>>8; v=((t0*(256-fy)+t1*fy+p['r2'])>>8)/255.
    return G.h(v,p['conv'])
G.bi=bi
def rate(p): bi.p=p; return (np.floor(K.sm(dict(K.P0,mode=p['mode'],avg=p['avg'],fin=p['fin'],m2=p['m2'],bias=p['bias'],rc='exact',rt='exact'))).astype(int)==K.want).mean()
if __name__=='__main__':
    V=dict(conv=('near','cut','exact'),mode=('near','cut','exact'),avg=('near','cut','exact'),fin=(.48,.49,.495,.5,.505,.51,.52),r1=(64,96,112,120,127,128,136,144,160,192),r2=(64,96,112,120,127,128,136,144,160,192),bx=(5,6,7,8),by=(5,6,7,8),ox=(-.5,-.25,.25,.5),oy=(-.5,-.25,.25,.5),m2=('near','cut'),bias=(0,1/1024,1/256))
    p=dict(P); best=rate(p); t0=time.time(); print('start %.4f'%best)
    for rnd in range(4):
        o=best
        for k in V:
            for v in V[k]:
                if time.time()-t0>105 or v==p[k]: continue
                q=dict(p); q[k]=v; r=rate(q)
                if r>best+1e-9: best,p=r,q; print('%.4f %s=%s'%(best,k,v),flush=True)
        if best==o: break
    print('best %.4f'%best,p)
