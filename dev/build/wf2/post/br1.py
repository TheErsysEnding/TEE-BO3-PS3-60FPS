"""br1.py: the bright pass: who writes its program with the numbers of the picture filled in?  (3d5ae0 in the interpreter, snapshot r20c)"""
import os; os.environ.setdefault('OPENBLAS_NUM_THREADS','1')
from t_glow import *
from fx import text
B,nb=lists(); D,R=play(B)
for i,(r,o) in enumerate(D):
    p=r.get(0x8e4,0); print(i,'fp %x ctl %x target %x'%(p,r.get(0x1d60,0),r.get(0x210,0)))
p=D[3][0][0x8e4]; ad=(0xc0000000 if p&3==1 else 0x30000000)+(p&~3); print('%x'%ad)
try: b=m.read(ad,1024); print('\n'.join(text(b)[:40]))
except Exception as e: print('no',e)
