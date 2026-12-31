"""down10.py: paired test of the rounding rules of the anisotropic read (first copy): share of equal values for the weights of the left / right probe separately"""
import os; os.environ.setdefault('OPENBLAS_NUM_THREADS','1'); import numpy as np
D=np.load('@BO3@/build/wf2/post/down5.npy').astype(int); X=D[:,:20].reshape(-1,4,5); Y=D[:,20]; a=X[:,1]; b=X[:,2]; act=(np.ptp(X[:,1:3,1:4].reshape(len(X),-1),1)>0)
mix=lambda p,q,f,r=128: (p*(256-f)+q*f+r)>>8
def rule(l,r,fy,h):                       # l = weight of the left texel in the left probe, r = weight of the right texel in the right probe
    L=mix(mix(a[:,1],a[:,2],256-l),mix(b[:,1],b[:,2],256-l),fy); Q=mix(mix(a[:,2],a[:,3],r),mix(b[:,2],b[:,3],r),fy); return (L+Q+h)>>1
R=[]
for fy in (126,127,128):
    for h in (0,1):
        for l in range(60,74): 
            for r in range(60,74): R.append((float((rule(l,r,fy,h)==Y)[act].mean()),fy,h,l,r))
R.sort(reverse=True); print('best (equal, y fraction, round up, left weight, right weight):'); [print(x) for x in R[:16]]
for q in ((127,1,64,64),(127,1,65,63),(127,1,65,64),(127,1,64,65),(127,1,65,65),(127,1,66,66),(128,1,64,64),(127,0,64,64),(127,0,65,65)): print(q,float((rule(q[2],q[3],q[0],q[1])==Y)[act].mean()))
# where two rules differ: which one hits
def pair(p,q):
    u=rule(p[2],p[3],p[0],p[1]); v=rule(q[2],q[3],q[0],q[1]); d=u!=v; print(p,'against',q,': differ',int(d.sum()),'first right',int((u==Y)[d].sum()),'second right',int((v==Y)[d].sum()))
pair((127,1,64,64),(127,1,65,65)); pair((127,1,65,63),(127,1,65,65)); pair((127,1,64,65),(127,1,65,65)); pair((127,1,65,64),(127,1,65,65)); pair((127,1,64,64),(127,0,64,64)); pair((127,1,64,64),(128,1,64,64)); pair((127,1,66,66),(127,1,65,65))
