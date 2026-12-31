"""mapdiff.py: the recorded lamp maps of two recordings of the same session (camera elsewhere, no part of ours active): how many depth values differ and by how much? Then the draws with the slightly different placement"""
import os,sys,collections; os.environ.setdefault('OPENBLAS_NUM_THREADS','1'); sys.path.insert(0,'@BO3@/build/wf2/shadow'); from sm import *
Z={}
for rec in ('frame1','frame2','frame3'):
    m=M(rec); Z[rec]=m.arr(0xc17b0000,1024*1024,'>u4').reshape(1024,1024).astype(np.int64)>>8
for a,b in (('frame2','frame3'),('frame1','frame2'),('frame1','frame3')):
    d=Z[a]-Z[b]; k=d!=0; y,x=np.nonzero(k)
    print(a,b,'lamp maps: %d of %d values differ;'%(k.sum(),k.size),'by lamp (row half, column half):',{(j,i):int(k[j*512:j*512+512,i*512:i*512+512].sum()) for j in (0,1) for i in (0,1)},' size of the difference:',collections.Counter(np.abs(d[k]).tolist()).most_common(6))
    if len(y): print('    box x %d..%d y %d..%d'%(x.min(),x.max(),y.min(),y.max()))
