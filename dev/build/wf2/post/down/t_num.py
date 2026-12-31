"""t_num.py: arithmetic of the two forms of the program (mkdown.A, mkdown.B), every instruction calculated in 32 / 16 bit:
1. all 65,536 pairs of bytes: the mixing = (129 a + 127 b + 128) >> 8, the rule measured from the chip's own memory (second copy: 23,027 of 23,040 recorded values)
2. two whole pictures (scenes of frame2 and frame3 as the simulator calculates them): the game's two passes with the rules of the chip's filter <-> our pass, also with small errors of the interpolated place
3. both against the rows 90 to 95 of 610000 that are still there in the recordings (result of the real chip): share of equal values"""
import os; os.environ.setdefault('OPENBLAS_NUM_THREADS','1'); import sys, re; sys.path[:0]=['@BO3@/build/wf2/post/down','@BO3@/build/wf2/post','@BO3@/src']; sys.argv=['x']
import numpy as np, ir, pm, mkdown; from fx import asm, IN
s=open('@BO3@/build/wf2/post/numtest.py').read(); s=s[:s.index('def edge(')].replace("elif o in ('TEX', 'TXL'): y = tex(i.tex, a)","elif o in ('TEX', 'TXD'): y = tex(a, b, c)"); G={'__name__':'nt'}; exec(s,G); run=G['run']; f32=np.float32; T0=IN.index('TEX0')
def load(t):
    try: return ir.load(asm(t))
    except Exception as e: print('ir.load',e); raise
PA,PB=load(mkdown.A),load(mkdown.B); mix=lambda p,q,f: (p*(256-f)+q*f+128)>>8
class Pic:
    """picture 960 x 720 read as the chip reads an 8 bit picture (place * 256 cut off, first along x, then along y, rounded to 8 bits each time); with steps 3 columns / 2 rows and the filter for slanted surfaces: two probes, 65/256 of a column on both sides, mean rounded up"""
    def __init__(s,a,aniso): s.a=a.astype(np.int32); s.an=aniso
    def one(s,u,v):
        x=np.floor(u*256).astype(np.int64); y=np.floor(v*256).astype(np.int64); i=x>>8; j=y>>8; fx=(x&255)[:,None]; fy=(y&255)[:,None]; g=lambda jj,ii: s.a[np.clip(jj,0,719),np.clip(ii,0,959)]
        return mix(mix(g(j,i),g(j,i+1),fx),mix(g(j+1,i),g(j+1,i+1),fx),fy)
    def __call__(s,c,dx=None,dy=None):
        u=c[0].astype(np.float64)*960-.5; v=c[1].astype(np.float64)*720-.5
        if dx is not None: ax=abs(dx[0].astype(np.float64)*960); ay=abs(dy[1].astype(np.float64)*720); assert np.allclose(ax,3) and np.allclose(ay,2) and not dx[1].any() and not dy[0].any(); an=True
        else: an=False
        if an or (dx is None and s.an): d=65/256; r=(s.one(u-d+1e-6 if 0 else u-d,v)+s.one(u+d,v)+1)>>1
        else: r=s.one(u,v)
        return (r.astype(f32)/f32(255)).astype(np.float16).astype(f32).T
if __name__=='__main__':
    a,b=[x.ravel() for x in np.meshgrid(np.arange(256),np.arange(256))]; n=len(a); want=(129*a+127*b+128)>>8
    for nm,P in (('A',PA),('B',PB)):
        for tr in (0,1):
            cnt=[0]
            def tx(c,dx=None,dy=None):                          # A: first read = upper row, second = lower; B: probes left/right of the upper row, then of the lower one (both probes the same byte here)
                k=cnt[0]; cnt[0]+=1; q=(a,b)[k] if nm=='A' else (a,a,b,b)[k]; return np.tile((q.astype(f32)/f32(255)).astype(np.float16).astype(f32),(4,1))
            r=run(P,{T0:np.zeros((n,4),f32)},tx,n,tr); q=np.floor(r.astype(np.float64)*255+.5).astype(int); print('form %s, %s: %d of %d pairs wrong; distance of the result from a whole byte at most %.4f steps'%(nm,'towards zero' if tr else 'to nearest',int((q!=want).any(0).sum()),n,float(np.abs(r.astype(np.float64)*255-q).max())))
    J,I=np.mgrid[0:180,0:320]; x=((I.ravel()+.5)/320); y=((J.ravel()+.5)/180); n=len(x); rng=np.random.default_rng(3)
    for k in (2,3):
        S=np.fromfile('@BO3@/build/wf2/post/sim/dn%d/s41_00f80000_960x720_cA.raw'%k,np.uint8).reshape(720,960,4).astype(np.int32); P=Pic(S,True)
        jj,ii=np.mgrid[0:360,0:320]; c=np.stack([(ii.ravel()+.5)/320-1e-8,(jj.ravel()+.5)/360-1e-7]); first=np.floor(P(c).astype(np.float64)*255+.5).astype(int).T.reshape(360,320,4)      # first copy, as the chip does it
        game=(129*first[0::2]+127*first[1::2]+128)>>8; M=pm.M('frame%d'%k,None); rec=np.frombuffer(M.rd(0xc0610000,0xa00*180),'u1').reshape(180,0xa00)[:,:1280].reshape(180,320,4)[90:96].astype(int)
        print('frame%d: rows 90 to 95 of the real chip: equal to the two passes of the game (calculated) %.4f, off by one %.4f'%(k,(game[90:96]==rec).mean(),(abs(game[90:96]-rec)==1).mean()))
        for nm,Q in (('A',PA),('B',PB)):
            for err in (0,1.2e-7,3e-7):
                e=(rng.random((2,n))-.5)*2*err; inp=np.zeros((n,4),f32); inp[:,0]=(x+e[0]).astype(f32); inp[:,1]=(y+e[1]).astype(f32); t=Pic(S,False); r=np.floor(run(Q,{T0:inp},t,n,0).astype(np.float64)*255+.5).astype(int).T.reshape(180,320,4); d=np.abs(r-game)
                print('   form %s, error of the place up to %.1e: values different from the two passes %d of %d, largest %d; rows 90 to 95 equal to the real chip %.4f'%(nm,err,int((d>0).sum()),d.size,int(d.max()),(r[90:96]==rec).mean()))
