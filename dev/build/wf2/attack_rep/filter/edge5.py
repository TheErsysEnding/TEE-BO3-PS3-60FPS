import sys,os; os.environ['OPENBLAS_NUM_THREADS']='1'; rec=(sys.argv[1:]+['frame2'])[0]; sys.argv=['x',rec,'1000']; sys.path.insert(0,'.')
import edge2 as G, numpy as np
yy,xx=np.mgrid[6:714,6:954]; y,x=yy.ravel(),xx.ravel(); S=G.S
# only pixels where the calculation surely takes the two-read or the four-read result (margins), all three colours counted singly
st=np.random.default_rng(0).permutation(len(x))[:330000]; y,x=y[st],x[st]; q=G.smooth(x,y,None,0,'exact','exact'); far=q['rng']>q['hi']*1.1+.01; y,x=y[far],x[far]; q={k:(v[far] if isinstance(v,np.ndarray) and v.shape[:1]==far.shape else v) for k,v in q.items() if k in ('o','two','four','use2','hi')}
print(rec,far.sum(),'pixels that are surely smoothed'); want=G.dst[y,x,1:].astype(float); two=q['two'][:,:3]*255; four=q['four'][:,:3]*255
nb=np.stack([S[y+j,x+i][:,:3] for j in (-2,-1,0,1,2) for i in (-2,-1,0,1,2)]); lo=nb.min(0); hi=nb.max(0); r=hi-lo
for R0 in (0,1,2,3):
    k=r==R0; D=(want-four)[k]; print('range %d in 5x5: %d values; chip outside of the values around: %d'%(R0,k.sum(),((want<lo)|(want>hi))[k].sum()))
    if R0==0: print('     chip - value:',dict(zip(*np.unique(D.round(3),return_counts=True)))); continue
    for nm,v in (('two',two),('four',four)):
        u=(q['use2'] if nm=='two' else ~q['use2'])[:,None]&k; f=(v-lo)[u]; w=(want-lo)[u]
        if R0==1: print('     %-4s part of n+1 by the exact value 0..1:'%nm,[(round(a,2),round(float(w[(f>=a)&(f<a+.1)].mean()),3),int(((f>=a)&(f<a+.1)).sum())) for a in np.arange(0,1,.1)])
        else: print('     %-4s chip - exact mean %+.3f spread %.3f'%(nm,(w-f).mean(),(w-f).std()))
