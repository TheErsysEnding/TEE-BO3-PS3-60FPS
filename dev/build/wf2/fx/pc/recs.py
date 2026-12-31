import os; os.environ.setdefault('OPENBLAS_NUM_THREADS','1')
import sys,struct; sys.path[:0]=['@BO3@/build/wf2/fpload']
from snapmem import Snap
for sn,a,b in (('fire',0x16b0890,0x16b0ab0),('fire',0x16b0ac0,0x16b0b60),('r20',0x16b0890,0x16b09b0)):
    S=Snap(sn); print(sn,hex(a)); tot=0
    for x in range(a,b,16):
        w=struct.unpack('>IIHHHH',S.rd(x,16)); tot+=w[5]; print('  %x: effect %x index memory %x  +8 %x  vertex base %x (%d)  B %d A %d'%((x,)+w[:4]+(w[3],)+w[4:]))
    print('  sprites',tot)
