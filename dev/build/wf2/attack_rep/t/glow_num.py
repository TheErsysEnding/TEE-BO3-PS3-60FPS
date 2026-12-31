"""glow_num.py : colour correction of the pictures frame2 and frame3 (scene and glow out of the simulator) with the game's program (half float glow) and with the part's two programs; also with a coarser filter of the chip (result of the two-way linear reading rounded to k bits)"""
import os,sys; os.environ['OPENBLAS_NUM_THREADS']='1'; sys.argv=['x','frame1','half']; sys.path.insert(0,'@BO3@/build/wf2/post')
import numpy as np, glowsim as G
f32=np.float32; D='@BO3@/build/wf2/attack_rep/sim/'
def one(tag,scene,g,bits=None,scale=1.0):
    sc=G.ch(scene,True); T0,T2=G.H_(G.flat(g)),G.H_(G.flat(sc)); hi,lo=G.split(g,0); so=G.H_(G.solid)
    q=(lambda f:f) if bits is None else (lambda f:lambda c:np.floor(f(c).astype(np.float64)*2**bits+.5).astype(f32)/f32(2**bits))
    TH,TL=q(G.H_(G.flat(hi))),q(G.H_(G.flat(lo))); old=lambda u,a:{0:T0,1:so,2:T2}[u](a); new=lambda u,a:{0:TH,1:so,2:T2,3:TL}[u](a); h,w=scene.shape
    a=G.colour(G.game,old,w,h,0); b=G.colour(G.ccg,new,w,h,0); d=np.abs(a-b).max(1); n=len(d); print('%-60s changed %6d (%.2f %%), > 1: %d, > 2: %d, largest %d, glow up to %.2f, mean change %+.4f'%(tag,(d>0).sum(),100*(d>0).mean(),(d>1).sum(),(d>2).sum(),d.max(),g[...,:3].max(),float((b-a).mean())),flush=True); return a,b
if __name__=='__main__':
    for n,k in (('frame2','o2'),('frame3','o3')):
        S=np.fromfile(D+k+'/s41_00f80000_960x720_cA.raw','>u4').astype(np.uint32).reshape(720,960); g=np.fromfile(D+k+'/s45_0064c000_160x90_fA.raw','>f2').reshape(90,160,4).astype(f32); g[...,3]=1
        a,b=one(n+', filter exact',S,g); R=np.fromfile(D+k+'/s45_009c0000_960x720_cA.raw','>u4').astype(np.uint32).reshape(720,960); r=np.stack([R>>16&255,R>>8&255,R&255],-1).reshape(-1,3).astype(int); print('   my picture of the game against the simulator: largest difference',np.abs(a[:,:3]-r).max(),'mean %.4f'%np.abs(a[:,:3]-r).mean())
        for bits in (8,9,10,12): one(n+', filter results rounded to %d bits'%bits,S,g,bits)
