import sys,os; os.environ['OPENBLAS_NUM_THREADS']='1'; sys.path.insert(0,'@BO3@/build/wf2/mem')
import numpy as np; from frame import Mem
F=Mem('frame2'); pic=lambda a,w,h,p:np.frombuffer(b''.join(F.b(a+y*p,w*4) for y in range(h)),np.uint8).reshape(h,w,4)
s=pic(0xc0f80000,960,720,0x1000).astype(np.float64); d=pic(0xc23b0000,1280,1080,0x1400).astype(int); print('means of the four bytes: input',s.mean((0,1)).round(2),'output',d.mean((0,1)).round(2)); print('input row 300',s[300,400:404].astype(int).tolist(),'output row 450',d[450,533:538].tolist())
Y,X=np.mgrid[250:780,200:1080]
def up(dx,dy):
    px=(X+.5+dx)*.75-.5; py=(Y+.5+dy)*2/3-.5; ix=np.floor(px+1e-9).astype(int); iy=np.floor(py+1e-9).astype(int); fx=(px-ix)[...,None]; fy=(py-iy)[...,None]; return (s[iy,ix]*(1-fx)+s[iy,ix+1]*fx)*(1-fy)+(s[iy+1,ix]*(1-fx)+s[iy+1,ix+1]*fx)*fy
for dy in (-2,-1,0,1,2): print(dy,[round(float(abs(up(dx,dy)[...,1:]-d[Y,X][...,1:]).mean()),3) for dx in (-2,-1,0,1,2)])
u=up(0,0)[...,1:]; o=d[Y,X][...,1:]
for k in range(3): 
    A=u[...,k].ravel(); B=o[...,k].ravel().astype(float); print('colour',k,'slope and offset',np.polyfit(A,B,1).round(4),'table',[(lo,round(float(B[(A>=lo)&(A<lo+1)].mean()),2)) for lo in (0,5,10,20,40,80,120,160,200)])
