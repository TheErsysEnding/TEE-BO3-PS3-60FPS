import os; os.environ.setdefault('OPENBLAS_NUM_THREADS','1')
import sys; sys.argv=['x']
from pm import *
for rec in ('frame1','frame2','frame3','hf0','hf1','hf2','fire','bild1'):
    try:
        m=M(rec,None); g=np.frombuffer(m.rd(0xc0000000+0x64c000,90*0xa00),'>f2').reshape(90,0xa00//8,4)[:,:160].astype(np.float32); b=np.frombuffer(m.rd(0xc0000000+0x598000,180*0xa00),'>f2').reshape(180,0xa00//8,4).astype(np.float32)
        print(rec,'glow max',g[...,:3].max((0,1)),'mean',g[...,:3].mean((0,1)),'bright pass max',b.max((0,1)))
    except Exception as e: print(rec,'-',str(e)[:80])
