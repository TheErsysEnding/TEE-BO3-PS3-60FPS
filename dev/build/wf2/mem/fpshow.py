"""fpshow.py record address(hex, chip offset) ... : pixel program at this chip memory offset as text"""
import sys; A = sys.argv[1:]; sys.argv = ['x']; sys.path[:0] = ['@BO3@/src', '@BO3@/build/wf2/mem']
from fpdis import dec; from frame import Mem
m = Mem(A[0])
for a in A[1:]:
    b = None
    for n in (0x4000, 0x1000, 0x400, 0x100):
        b = m.b(m.h[5] + (int(a, 16) & ~3), n)
        if b: break
    if not b: print(a, 'not in the recording'); continue
    L, K, R = dec(b); print('==', a, len(L), 'instructions', K, 'numbers, registers', sorted(R)); print('\n'.join(L))
