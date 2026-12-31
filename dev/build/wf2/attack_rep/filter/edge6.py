import sys,os; os.environ['OPENBLAS_NUM_THREADS']='1'; rec=(sys.argv[1:]+['frame2'])[0]; sys.argv=['x',rec,'1000']; sys.path.insert(0,'.')
import edge2 as G, numpy as np, pbsets
yy,xx=np.mgrid[6:714,6:954]; y,x=yy.ravel(),xx.ravel(); st=np.random.default_rng(0).permutation(len(x))[:120000]; y,x=y[st],x[st]
q=G.smooth(x,y,None,0,'exact','exact'); far=q['rng']>q['hi']*1.1+.01; y,x=y[far],x[far]; want=G.dst[y,x,1:].astype(int); r8=lambda v:np.floor(np.clip(v,0,1)*255+.5).astype(int); A0,B0,C0,D0=pbsets.A_,pbsets.B_,pbsets.C_,pbsets.D_; print(len(x),'surely smoothed pixels')
def rate(**k):
    q=G.smooth(x,y,**k); best=np.minimum(np.abs(r8(q['two'][:,:3])-want).max(1),np.abs(r8(q['four'][:,:3])-want).max(1)); e=np.abs(r8(q['o'][:,:3])-want).max(1); return '%.4f equal, %.4f within 1; best of both branches %.4f %.4f'%((e==0).mean(),(e<=1).mean(),(best==0).mean(),(best<=1).mean())
for a in (.25,.3,.33,.36,.4): pbsets.A_,pbsets.B_=A0*a/.33,B0*a/.33; print('near distance %.2f:'%a,rate(wb=8,wt=0,rf='exact',mode='near'),flush=True)
pbsets.A_,pbsets.B_=A0,B0
for c in (1.5,1.75,1.9,2.1,2.25): pbsets.C_,pbsets.D_=C0*c/2,D0*c/2; print('far distance %.2f:'%c,rate(wb=8,wt=0,rf='exact',mode='near'),flush=True)
pbsets.C_,pbsets.D_=C0,D0
