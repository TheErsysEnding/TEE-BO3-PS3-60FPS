import sys,os; os.environ['OPENBLAS_NUM_THREADS']='1'; rec=(sys.argv[1:]+['frame2'])[0]; sys.argv=['x',rec,'1000']; sys.path.insert(0,'.')
import edge2 as G, numpy as np
yy,xx=np.mgrid[6:714,6:954]; y,x=yy.ravel(),xx.ravel(); st=np.random.default_rng(0).permutation(len(x))[:250000]; y,x=y[st],x[st]; q=G.smooth(x,y,8,1,'exact','cut'); far=q['rng']>q['hi']*1.1+.01
S=G.S; want=G.dst[y,x,1:].astype(float); four=q['four'][:,:3]*255; two=q['two'][:,:3]*255; L=q['four'][:,3]; nb=np.stack([S[y+j,x+i] for j in (-2,-1,0,1,2) for i in (-2,-1,0,1,2)]); rng=(nb.max(0)-nb.min(0))
lo=np.minimum(np.minimum(nb[6,:,3],nb[8,:,3]),np.minimum(nb[16,:,3],nb[18,:,3])); m=.02
t=q['taps']; corner_lo=None
z=np.abs(two-four).max(1)
F4=far&~q['use2']; F2=far&q['use2']
for nm,sel,v in (('four',F4,four),('two',F2,two)):
    print(nm,sel.sum(),'pixels')
    for a,b in ((0,4),(4,8),(8,16),(16,32),(32,64),(64,128),(128,256)):
        k=sel[:,None]&(rng[:,:3]>=a)&(rng[:,:3]<b); e=np.abs(want-v)[k]; d=(want-v)[k]
        if e.size>30: print('  range %3d..%3d: %6d values, |chip-exact| median %.3f 75%% %.3f 90%% %.3f 97%% %.3f; mean of the middle ones %+.3f'%(a,b,e.size,*np.percentile(e,(50,75,90,97)),d[np.abs(d)<1.5].mean()))
# luma range small or large: does the direction matter?
k=F4; al=rng[:,3]
for a,b in ((0,8),(8,16),(16,32),(32,64),(64,256)):
    s=k&(al>=a)&(al<b); e=np.abs(want-four)[s]
    if e.size>30: print('  luma range %3d..%3d: %6d values median %.3f 75%% %.3f 90%% %.3f'%(a,b,e.size,*np.percentile(e,(50,75,90))))
