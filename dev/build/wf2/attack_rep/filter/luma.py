"""luma.py : independent proof with the recorded picture 9c0000 alone.  The colour correction reads the colour cube (8 bit, mixed between 8 points), writes that result as R G B and writes A = 0.299 R + 0.587 G + 0.114 B calculated
from the UNROUNDED result of the read.  If the chip's read has only 8 bits, A can be calculated exactly from the stored R G B; with more bits A would often be one step beside it."""
import sys,os; os.environ['OPENBLAS_NUM_THREADS']='1'; sys.argv=['x']; sys.path[:0]=['@BO3@/build/wf2/mem']
import numpy as np; from frame import Mem
for rec in ('frame2','frame3'):
    F=Mem(rec); p=np.frombuffer(b''.join(F.b(0xc09c0000+y*0x1000,3840) for y in range(720)),np.uint8).reshape(720,960,4).astype(np.float64); A,R,G,B=[p[...,k] for k in range(4)]
    v=.299*R+.587*G+.114*B; d=A-np.floor(v+.5); near=np.abs(v-np.floor(v)-.5)<.03
    print(rec,'A exactly as from the stored R G B: %.3f %% of 691200, without the %.1f %% that lie on the border of two steps: %.4f %%; differences'%(100*(d==0).mean(),100*near.mean(),100*(d==0)[~near].mean()),dict(zip(*np.unique(d,return_counts=True))))
    # the same for a calculated chip with exact reads: R G B with random parts below 8 bits
    r=np.random.default_rng(1); e=.299*(R+r.random(R.shape)-.5)+.587*(G+r.random(R.shape)-.5)+.114*(B+r.random(R.shape)-.5); print('     if the read had many bits, it would be about %.1f %%'%(100*(np.floor(e+.5)==np.floor(v+.5)).mean()))
