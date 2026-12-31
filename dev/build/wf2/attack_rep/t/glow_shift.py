"""glow_shift.py : what the split pass really reads: the blur pass gives its pixel program TEX0.zw = own pixel (-0.5, +0.5) in texels (constants 1d2: -0.5 / +0.5), so the author's program reads the mean of 4 glow pixels.
Effect on the finished picture (frame2, frame3), and with the repaired coordinates"""
import os,sys; os.environ['OPENBLAS_NUM_THREADS']='1'; sys.path.insert(0,'@BO3@/build/wf2/attack_rep/t'); from glow_num import *
def shifted(g): X=np.arange(160); Y=np.arange(90); xm=np.clip(X-1,0,159); yp=np.clip(Y+1,0,89); return ((g+g[:,xm]+g[yp]+g[yp][:,xm])/4).astype(f32)
for n,k in (('frame2','o2'),('frame3','o3')):
    S=np.fromfile(D+k+'/s41_00f80000_960x720_cA.raw','>u4').astype(np.uint32).reshape(720,960); g=np.fromfile(D+k+'/s45_0064c000_160x90_fA.raw','>f2').reshape(90,160,4).astype(f32); g[...,3]=1
    sc=G.ch(S,True); T0,T2=G.H_(G.flat(g)),G.H_(G.flat(sc)); so=G.H_(G.solid); old=lambda u,a:{0:T0,1:so,2:T2}[u](a); a=G.colour(G.game,old,960,720,0)
    for tag,q in (('as the part draws it (glow half a pixel beside)',shifted(g)),('own pixel',g)):
        hi,lo=G.split(q,0); TH,TL=G.H_(G.flat(hi)),G.H_(G.flat(lo)); new=lambda u,x:{0:TH,1:so,2:T2,3:TL}[u](x); b=G.colour(G.ccg,new,960,720,0); d=np.abs(a-b).max(1); print('%s %-48s changed %6d (%.1f %%), > 1: %d (%.1f %%), > 2: %d, > 4: %d, largest %d'%(n,tag,(d>0).sum(),100*(d>0).mean(),(d>1).sum(),100*(d>1).mean(),(d>2).sum(),(d>4).sum(),d.max()),flush=True)
