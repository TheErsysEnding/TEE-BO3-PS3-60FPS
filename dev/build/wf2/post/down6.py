"""down6.py: exact rule of the first copy: two probes at x -+ .25 texel (anisotropic filter), which rounding?  share of equal values, input = calculated scene"""
import os; os.environ.setdefault('OPENBLAS_NUM_THREADS','1'); import numpy as np, itertools
D=np.load('@BO3@/build/wf2/post/down5.npy').astype(int); X=D[:,:20].reshape(-1,4,5); Y=D[:,20]      # rows dy -1..2, columns dx -1..3 (column 1 of the three = index 2)
a=X[:,1]; b=X[:,2]; act=(np.ptp(X[:,1:3,1:4].reshape(len(X),-1),1)>0); print('values',len(Y),'with any contrast in the 3 x 2 texels',act.sum())
mix=lambda p,q,f,r=128: (p*(256-f)+q*f+r)>>8
R={}
for d in (56,60,62,63,64,65,66,68,72):
    for fy in (126,127,128,129):
        L=mix(mix(a[:,1],a[:,2],256-d),mix(b[:,1],b[:,2],256-d),fy); Q=mix(mix(a[:,2],a[:,3],d),mix(b[:,2],b[:,3],d),fy)
        for n,v in (('(L+R)>>1',(L+Q)>>1),('(L+R+1)>>1',(L+Q+1)>>1)): R['x then y, d %d/256, fy %d, %s'%(d,fy,n)]=v
        L2=(a[:,1]*d+a[:,2]*(256-d))*(256-fy)+(b[:,1]*d+b[:,2]*(256-d))*fy; Q2=(a[:,2]*(256-d)+a[:,3]*d)*(256-fy)+(b[:,2]*(256-d)+b[:,3]*d)*fy
        R['full numbers, d %d/256, fy %d, rounded at the end'%(d,fy)]=(L2+Q2+65536)>>17
        R['x full, rounded in y per probe, d %d/256, fy %d, +1>>1'%(d,fy)]=(((L2+32768)>>16)+((Q2+32768)>>16)+1)>>1
        R['x full, rounded in y per probe, d %d/256, fy %d, >>1'%(d,fy)]=(((L2+32768)>>16)+((Q2+32768)>>16))>>1
for n,v in sorted(R.items(),key=lambda t:-(t[1]==Y)[act].mean())[:14]: print('%-75s equal %.4f (contrast %.4f) off by one %.4f'%(n,(v==Y).mean(),(v==Y)[act].mean(),(abs(v-Y)==1)[act].mean()),'mean of chip - rule (|d|<3) %+.3f'%(Y-v)[act&(abs(Y-v)<3)].mean())
