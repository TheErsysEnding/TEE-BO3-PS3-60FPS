"""edgefit.py [frame2|frame3] : how exactly does the REAL chip read an 8 bit picture between the points?  Measured from the recorded memory: the edge smoothing reads 9c0000 (8 bit, stays in memory) with four filtered reads
per edge pixel, takes their mean and writes f80000 (stays in memory too).  The program of the game is calculated for these pixels with different filters (bits of the weights, bits of the result) and compared with what the chip wrote."""
import sys,os,itertools; os.environ['OPENBLAS_NUM_THREADS']='1'; A=sys.argv[1:]; rec=next((a for a in A if a.startswith('frame')),'frame2'); sys.argv=['x']
sys.path[:0]=['@BO3@/build/wf2/post','@BO3@/src','@BO3@/build/wf2/mem']
import numpy as np; from frame import Mem; f32=np.float32; N=int(next((a for a in A if a.isdigit()),40000))
F=Mem(rec); W,H,P=960,720,0x1000
pic=lambda a:np.frombuffer(b''.join(F.b(a+y*P,W*4) for y in range(H)),np.uint8).reshape(H,W,4)      # A R G B
src=pic(0xc09c0000); dst=pic(0xc0f80000); prog=F.b(0xc31c7840,880)
import ir,numtest,pbsets; from fx import words,IN,text; prog=prog[:words(prog)[1]]; L=ir.load(prog); print(rec,'program',len(prog),'bytes; pixels changed by the pass: %.1f %%'%(100*(src[...,1:]!=dst[...,1:]).any(2).mean()))
R=np.random.default_rng(3); ch=np.argwhere((src[...,1:]!=dst[...,1:]).any(2)); ch=ch[(ch[:,0]>4)&(ch[:,0]<H-5)&(ch[:,1]>4)&(ch[:,1]<W-5)]; ch=ch[R.permutation(len(ch))[:N]]; n=len(ch); y,x=ch.T; want=dst[y,x,1:].T.astype(int)
xy=np.stack([(x+.5)/W,(y+.5)/H],1).astype(f32); d=np.array([.5/960,.5/720],f32); T=lambda s:IN.index(s)
inp={T('TEX0'):np.concatenate([xy-d,xy+d],1).astype(f32),T('TEX1'):np.concatenate([xy,xy*0],1).astype(f32),T('TEX2'):np.tile(np.array([0,0,pbsets.A_,pbsets.B_],f32),(n,1)),T('TEX3'):np.tile(np.array([0,0,pbsets.C_,pbsets.D_],f32),(n,1))}
S=np.concatenate([src[...,1:],src[...,:1]],2).astype(np.float64)                                     # R G B A
def quant(v,b,tr):
    if b is None: return v
    k=2.**b; return (np.floor(v*k) if tr else np.floor(v*k+.5))/k
def reader(wb,wt,rb,rt):
    def tex(u,c):
        px=np.nan_to_num(c[0].astype(np.float64)*W,nan=0,posinf=1e5,neginf=-1e5)-.5; py=np.nan_to_num(c[1].astype(np.float64)*H,nan=0,posinf=1e5,neginf=-1e5)-.5
        px=quant(px,wb,wt); py=quant(py,wb,wt); ix=np.floor(px).astype(int); iy=np.floor(py).astype(int); fx=(px-ix)[:,None]; fy=(py-iy)[:,None]
        X0,X1=np.clip(ix,0,W-1),np.clip(ix+1,0,W-1); Y0,Y1=np.clip(iy,0,H-1),np.clip(iy+1,0,H-1)
        v=(S[Y0,X0]*(1-fx)+S[Y0,X1]*fx)*(1-fy)+(S[Y1,X0]*(1-fx)+S[Y1,X1]*fx)*fy                       # 0..255
        if rb is not None: k=2.**(rb-8); v=(np.floor(v*k) if rt else np.floor(v*k+.5))/k              # rb bits for 0..255
        return (v/255).T.astype(f32)
    return tex
def test(wb,wt,rb,rt,trunc=1):
    o=numtest.run(L,inp,reader(wb,wt,rb,rt),n,trunc)[:3]; g=np.floor(np.clip(o,0,1).astype(np.float64)*255+.5).astype(int); e=np.abs(g-want); return (e==0).mean(),(e.max(0)==0).mean(),(e.max(0)>1).mean()
if __name__=='__main__':
    print(n,'edge pixels; part of the colour values equal to the chip / pixels equal in all three / pixels off by more than 1'); res=[]
    for wb,wt in ((None,0),(8,0),(8,1),(6,0),(5,0),(4,0)):
        for rb in (None,8):
            a=test(wb,wt,rb,0); res.append((a,(wb,wt,rb,0))); print('weights %-5s %s result %-5s: %.4f %.4f  >1: %.4f'%(wb if wb else 'exact','cut  ' if wt else 'round',rb if rb else 'exact',*a),flush=True)
