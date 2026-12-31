"""edge11.py : filters in two steps with rounding in between (first along x or along y), searched by how many colour values are exactly the chip's"""
import sys,os,time; os.environ['OPENBLAS_NUM_THREADS']='1'; rec=(sys.argv[1:]+['frame2'])[0]; sys.argv=['x',rec]; sys.path.insert(0,'.')
import edge8 as K, numpy as np; Q,G,E=K.Q,K.G,K.G.E; S=G.S; W,H=960,720
sub=np.random.default_rng(1).permutation(len(K.x))[:3000]; K.x,K.y,K.want=K.x[sub],K.y[sub],K.want[sub]
def rd(kind,bits):
    k=2.**(bits-8)
    return {'n':lambda v:np.floor(v*k+.5)/k,'d':lambda v:np.ceil(v*k-.5)/k,'c':lambda v:np.floor(v*k)/k,'x':lambda v:v}[kind]
def two(order,r1,r2):
    def bi(cx,cy,wb,wt,rf):
        px=E.quant(cx*W-.5,wb,wt); py=E.quant(cy*H-.5,wb,wt); ix=np.floor(px).astype(int); iy=np.floor(py).astype(int); fx=(px-ix)[:,None]; fy=(py-iy)[:,None]; X0,X1=np.clip(ix,0,W-1),np.clip(ix+1,0,W-1); Y0,Y1=np.clip(iy,0,H-1),np.clip(iy+1,0,H-1); a,b,c,d=S[Y0,X0],S[Y0,X1],S[Y1,X0],S[Y1,X1]
        if order=='xy': t0=r1(a*(1-fx)+b*fx); t1=r1(c*(1-fx)+d*fx); v=r2(t0*(1-fy)+t1*fy)
        elif order=='yx': t0=r1(a*(1-fy)+c*fy); t1=r1(b*(1-fy)+d*fy); v=r2(t0*(1-fx)+t1*fx)
        else: v=r2(r1(a*(1-fx)*(1-fy))+r1(b*fx*(1-fy))+r1(c*(1-fx)*fy)+r1(d*fx*fy))                       # four products
        return v/255
    return bi
R=[]; t0=time.time()
for wb,wt in ((8,1),(8,0),(6,0),(5,0),(4,0)):
    for order in ('xy','yx','4'):
        for k1,b1 in (('n',8),('d',8),('c',8),('n',9),('n',10)):
            for k2,b2 in (('n',8),('d',8),('c',8),('n',9),('x',0)):
                if time.time()-t0>104: continue
                G.bi=two(order,rd(k1,b1),rd(k2,b2) if k2!='x' else rd('x',8)); g=np.floor(K.sm(dict(K.P0,wb=wb,wt=wt,rc='exact',rt='exact'))).astype(int); R.append(((g==K.want).mean(),wb,wt,order,k1+str(b1),k2+str(b2)))
R.sort(reverse=True); [print('%.4f'%r[0],r[1:]) for r in R[:14]]; print(len(R),'tried; worst %.4f'%R[-1][0])
