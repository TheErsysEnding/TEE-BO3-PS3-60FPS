"""pattern.py: the shape of the differences of the lamp maps between frame1 and frame2, in blocks of 8 x 8 texels (number of texels that differ, 9 = 9 and more), and the raw words with their low byte"""
import os,sys,collections; os.environ.setdefault('OPENBLAS_NUM_THREADS','1'); sys.path.insert(0,'@BO3@/build/wf2/shadow'); from sm import *
R={r:M(r).arr(0xc17b0000,1024*1024,'>u4').reshape(1024,1024).astype(np.int64) for r in ('frame1','frame2','frame3')}
a,b=R['frame1'],R['frame2']; d=(a>>8)-(b>>8)
print('low bytes (stencil) frame1:',collections.Counter((a&255).reshape(-1).tolist()).most_common(3),'frame2:',collections.Counter((b&255).reshape(-1).tolist()).most_common(3))
for name,(y0,x0) in (('quarter 1,1',(512,512)),('quarter 1,0',(512,0)),('quarter 0,0',(0,0))):
    q=d[y0:y0+512,x0:x0+512]; k=(q!=0).reshape(64,8,64,8).sum((1,3)); ys=[i for i in range(64) if k[i].any()]
    print(name,'rows of blocks',ys[0],'..',ys[-1])
    for i in range(ys[0],ys[-1]+1): print('%3d '%(8*i)+''.join('.' if v==0 else str(min(v,9)) for v in k[i]))
    y,x=np.nonzero(q); s=np.sign(q[y,x]); print('sign + %d - %d'%((s>0).sum(),(s<0).sum()))
