"""pooluse.py: how full the command memory of a picture is (word fd + da268) in the snapshots"""
import os; os.environ.setdefault('OPENBLAS_NUM_THREADS','1')
import sys; sys.path.insert(0,'@BO3@/build/wf2/attack_order_b/chain')
from snap import S
for n in ('r20','fire'):
    s=S(n); fd=s.u(0xe0be58); print(n,'fd %x'%fd)
    for d in (0,1,-1):
        try:
            for f in sorted({s.u(a) for a in (0xe0be58,0xe0be5c,0xe0be54,0xe0be60)}):
                if f<0x10000 or f>0x40000000: continue
                try: print('   fd %x pool %x picture %d used %x (limit 36fb00 -> %.0f KB free)'%(f,s.u(f+0xca508),s.u(f+0xca60c),s.u(f+0xda268),(0x36fb00-s.u(f+0xda268))/1024))
                except KeyError: pass
            break
        except KeyError as x: print(x); break
