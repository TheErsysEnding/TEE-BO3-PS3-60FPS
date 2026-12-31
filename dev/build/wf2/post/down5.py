"""down5.py: first copy f80000 (960x720) -> 520000 (320x360) on the real chip: which texels does it read with which weights?  Input = the scene calculated by the simulator (frame2, frame3), output = rows 180..191 of 520000 in the recordings.
Fit of the weights of 6 x 4 texels (robust: only pixels whose result is close to the first guess), and the share of values that are equal for several exact rules"""
import os; os.environ.setdefault('OPENBLAS_NUM_THREADS','1'); import sys; sys.argv=['x']; import pm, numpy as np
P='@BO3@/build/wf2/post/sim/dn%d/s41_00f80000_960x720_cA.raw'; X=[]; Y=[]; Q=[]
for k in (2,3):
    S=np.fromfile(P%k,np.uint8).reshape(720,960,4).astype(float); m=pm.M('frame%d'%k,None); A=np.frombuffer(m.rd(0xc0520000,0xa00*360),'u1').reshape(360,0xa00)[:,:1280].reshape(360,320,4).astype(float)
    J=np.arange(180,192); I=np.arange(1,318); T=np.stack([S[np.ix_(2*J+dy,3*I+dx)] for dy in (-1,0,1,2) for dx in (-1,0,1,2,3)],-1); R=A[np.ix_(J,I)]
    c=T[...,7] if 0 else (T[...,5+2]+T[...,10+2])/2; print('frame%d'%k,'channel means scene',S[360:384].mean((0,1)).round(1),'copy',R.mean((0,1)).round(1),'mean difference with column 1:',np.abs(c-R).mean((0,1)).round(3),'median',np.median(np.abs(c-R),axis=(0,1)))
    for ch in range(4):
        if S[360:384,:,ch].std()<1: continue
        X.append(T[...,ch,:].reshape(-1,20)); Y.append(R[...,ch].ravel())
X=np.concatenate(X); Y=np.concatenate(Y); ok=np.abs(X[:,[7,12]].mean(1)-Y)<12
for it in range(8):
    w,*_=np.linalg.lstsq(X[ok],Y[ok],rcond=None); r=Y-X@w; s=np.median(np.abs(r[ok])); ok=np.abs(r)<max(3*s,1.)
print('used %d of %d, typical rest %.3f'%(ok.sum(),len(ok),s)); print('weights, rows dy -1..2, columns dx -1..3'); print(w.reshape(4,5).round(3)); print('sum',w.sum().round(4))
np.save('down5.npy',np.concatenate([X,Y[:,None]],1).astype('f4'))
