import sys,os; os.environ['OPENBLAS_NUM_THREADS']='1'; sys.argv=['x','frame2','1000']; sys.path.insert(0,'.')
import edge2 as G, numpy as np
R=np.random.default_rng(2); yy,xx=np.mgrid[6:714,6:954]; k=R.permutation(yy.size)[:200000]; y,x=yy.ravel()[k],xx.ravel()[k]
ch=(G.dst[y,x,1:]!=G.src[y,x,1:]).any(1); y,x=y[ch],x[ch]; want=G.dst[y,x,1:].astype(float); q=G.smooth(x,y,8,1,'exact','exact'); v=q['o'][:,:3]*255; d=want-v; ok=(np.abs(d).max(1)<1.6)&~q['flat']; print(len(x),'changed pixels, near the calculated value:',ok.mean())
D=d[ok]; X,Y=x[ok],y[ok]; V=v[ok]
print('mean of chip - exact: %.3f'%D.mean(),'histogram -1.6..1.6',np.histogram(D,np.arange(-1.6,1.61,.2))[0]/D.size)
print('by x&3, y&3:'); print(np.round([[D[(X&3==i)&(Y&3==j)].mean() for i in range(4)] for j in range(4)],3))
print('by x&1,y&1 spread:',np.round([[D[(X&1==i)&(Y&1==j)].std() for i in range(2)] for j in range(2)],3))
print('by size of the value:',[('%d..%d'%(a,b),round(float(D[(V>=a)&(V<b)].mean()),3),round(float(D[(V>=a)&(V<b)].std()),3),int(((V>=a)&(V<b)).sum())) for a,b in ((0,8),(8,16),(16,32),(32,64),(64,128),(128,256))])
# correlation between the three colours of one pixel
print('correlation R-G %.3f R-B %.3f'%(np.corrcoef(D[:,0],D[:,1])[0,1],np.corrcoef(D[:,0],D[:,2])[0,1]))
