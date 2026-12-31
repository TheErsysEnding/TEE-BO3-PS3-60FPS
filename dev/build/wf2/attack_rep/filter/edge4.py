import sys,os; os.environ['OPENBLAS_NUM_THREADS']='1'; sys.argv=['x','frame2','1000']; sys.path.insert(0,'.')
import edge2 as G, numpy as np
yy,xx=np.mgrid[6:714,6:954]; ch=(G.dst[6:714,6:954,1:]!=G.src[6:714,6:954,1:]).any(2); y,x=yy[ch],xx[ch]; print(len(x),'changed pixels')
want=G.dst[y,x,1:].astype(float); q=G.smooth(x,y,None,0,'exact','exact'); two=q['two'][:,:3]*255; four=q['four'][:,:3]*255; dt=np.abs(want-two).max(1); df=np.abs(want-four).max(1)
for nm,v,sel in (('two',two,(dt<1.3)&(df>3)),('four',four,(df<1.3)&(dt>3)),('two, in flat surroundings',two,(dt<1.3)&(np.abs(two-four).max(1)<.8))):
    D=(want-v)[sel]; X,Y=x[sel],y[sel]; S=G.S; gx=(S[Y,X+1]-S[Y,X-1])[:,:3]/2; gy=(S[Y+1,X]-S[Y-1,X])[:,:3]/2; lap=(S[Y,X+1]+S[Y,X-1]+S[Y+1,X]+S[Y-1,X]-4*S[Y,X])[:,:3]
    M=np.stack([gx.ravel(),gy.ravel(),lap.ravel(),np.ones(gx.size)],1); c,r,_,_=np.linalg.lstsq(M,D.ravel(),rcond=None); res=D.ravel()-M@c
    print('%-28s %6d pixels: chip - exact mean %+.3f spread %.3f; per step of gradient x %+.4f y %+.4f, curvature %+.4f, rest %+.4f; spread left %.3f'%(nm,sel.sum(),D.mean(),D.std(),*c,res.std()))
    for lo,hi in ((0,1),(1,2),(2,4),(4,8),(8,16),(16,99)):
        k=(np.abs(gx)+np.abs(gy)>=lo)&(np.abs(gx)+np.abs(gy)<hi)
        if k.sum()>50: print('      gradient %d..%d: %6d values, mean %+.3f spread %.3f'%(lo,hi,k.sum(),D[k].mean(),D[k].std()))
