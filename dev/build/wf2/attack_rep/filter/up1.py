"""up1.py [frame2|frame3] : the enlargement 960x720 -> 1280x1080 (one filtered read per pixel, both pictures stand in the recorded memory): weights and rounding of the chip's filter for 8 bit pictures"""
import sys,os; os.environ['OPENBLAS_NUM_THREADS']='1'; rec=(sys.argv[1:]+['frame2'])[0]; sys.path.insert(0,'@BO3@/build/wf2/mem')
import numpy as np; from frame import Mem
F=Mem(rec); pic=lambda a,w,h,p:np.frombuffer(b''.join(F.b(a+y*p,w*4) for y in range(h)),np.uint8).reshape(h,w,4)
s=pic(0xc0f80000,960,720,0x1000)[...,1:].astype(np.float64); d=pic(0xc23b0000,1280,1080,0x1400)[...,1:].astype(int)
Y,X=np.mgrid[250:780,200:1080]; px=(X+.5)*.75-.5; py=(Y+.5)*2/3-.5; ix=np.floor(px+1e-9).astype(int); iy=np.floor(py+1e-9).astype(int); fx=px-ix; fy=py-iy; a,b,c,e=s[iy,ix],s[iy,ix+1],s[iy+1,ix],s[iy+1,ix+1]; D=d[Y,X]
print(rec,'fractions x',np.unique(np.round(fx,4)),'y',np.unique(np.round(fy,4)))
def val(gx,gy): gx=gx[...,None]; gy=gy[...,None]; return (a*(1-gx)+b*gx)*(1-gy)+(c*(1-gx)+e*gx)*gy
v=val(fx,fy); r=np.floor(v+.5); print('equal to the exact calculation: %.4f, off by > 1: %.4f, mean of chip - exact %.4f'%((r==D).mean(),(abs(r-D)>1).mean(),(D-v)[abs(D-v)<3].mean()))
for f in np.unique(np.round(fy,4)):
    for g in np.unique(np.round(fx,4)):
        k=(abs(fy-f)<1e-3)&(abs(fx-g)<1e-3); q=(D-v)[k]; ok=abs(q)<3; print('fy %.4f fx %.4f: equal %.4f  chip-exact mean %+.4f spread %.4f (0.2887 = only the rounding to 8 bits)'%(f,g,(r[k]==D[k]).mean(),q[ok].mean(),q[ok].std()))
# which weights fit best, separately in x and y
for f in np.unique(np.round(fy,4)):
    k=(abs(fy-f)<1e-3); best=[]
    for w in np.arange(0,65)/64:
        vv=val(fx,np.full_like(fy,w)); best.append(((np.floor(vv+.5)==D)[k].mean(),w))
    print('fy %.4f best weights (in 1/64):'%f,[(round(m,4),w*64) for m,w in sorted(best,reverse=True)[:4]])
for g in np.unique(np.round(fx,4)):
    k=(abs(fx-g)<1e-3); best=[]
    for w in np.arange(0,65)/64:
        vv=val(np.full_like(fx,w),fy); best.append(((np.floor(vv+.5)==D)[k].mean(),w))
    print('fx %.4f best weights (in 1/64):'%g,[(round(m,4),w*64) for m,w in sorted(best,reverse=True)[:4]])
