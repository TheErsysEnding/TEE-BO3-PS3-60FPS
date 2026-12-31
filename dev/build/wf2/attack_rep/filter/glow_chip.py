"""glow_chip.py : the glow part with the filter of the REAL chip (rule found with edge12.py: 8 bit pictures are mixed first along x, rounded to 8 bits, then along y, rounded to 8 bits): colour correction of frame2 and frame3
against the game's half float glow.  Also other forms of the glow: one picture with the square root, 16 bit numbers"""
import os,sys; os.environ['OPENBLAS_NUM_THREADS']='1'; sys.argv=['x','frame1','half']; sys.path[:0]=['@BO3@/build/wf2/post','@BO3@/build/wf2/attack_rep/t']
import numpy as np, glowsim as G; f32=np.float32; D='@BO3@/build/wf2/attack_rep/sim/'
def chip8(t):
    """8 bit picture read like the real chip does"""
    h,w=t.shape[:2]; q=np.floor(t.astype(np.float64)*255+.5).astype(np.int64)
    def r(c):
        px=np.floor((c[0].astype(np.float64)*w-.5)*256-.25).astype(np.int64); py=np.floor((c[1].astype(np.float64)*h-.5)*256-.25).astype(np.int64); x,y=px>>8,py>>8; fx,fy=(px&255)[:,None],(py&255)[:,None]; X=lambda i:np.clip(i,0,w-1); Y=lambda i:np.clip(i,0,h-1)
        a=(q[Y(y),X(x)]*(256-fx)+q[Y(y),X(x+1)]*fx+128)>>8; b=(q[Y(y+1),X(x)]*(256-fx)+q[Y(y+1),X(x+1)]*fx+128)>>8; return (((a*(256-fy)+b*fy+128)>>8)/255.).T.astype(f32)
    return r
def scenes():
    for n,k in (('frame2','o2'),('frame3','o3')):
        S=np.fromfile(D+k+'/s41_00f80000_960x720_cA.raw','>u4').astype(np.uint32).reshape(720,960); g=np.fromfile(D+k+'/s45_0064c000_160x90_fA.raw','>f2').reshape(90,160,4).astype(f32); g[...,3]=1; yield n,S,g
def show(tag,a,b): d=np.abs(a-b).max(1); n=len(d); print('%-62s changed %6d (%.2f %%), > 1: %d (%.2f %%), > 2: %d, > 4: %d, largest %d, mean change %+.4f'%(tag,(d>0).sum(),100*(d>0).mean(),(d>1).sum(),100*(d>1).mean(),(d>2).sum(),(d>4).sum(),d.max(),(b.astype(int)-a).mean()),flush=True)
if __name__=='__main__':
    for n,S,g in scenes():
        sc=G.ch(S,True); T0,T2=G.H_(G.flat(g)),G.H_(G.flat(sc)); so=G.H_(G.solid); hi,lo=G.split(g,0); a=G.colour(G.game,lambda u,c:{0:T0,1:so,2:T2}[u](c),960,720,0)
        for nm,f in (('exact filter',G.flat),('filter of the real chip',chip8)):
            H,L=G.H_(f(hi)),G.H_(f(lo)); b=G.colour(G.ccg,lambda u,c:{0:H,1:so,2:T2,3:L}[u](c),960,720,0); show('%s glow in two 8 bit pictures, %s'%(n,nm),a,b)
