"""zone1.py: memory blocks of the last loaded files; to which block do the pictures' chip addresses belong"""
import sys; sys.path[:0] = ['@BO3@/build/wf2/fpload']
from snapmem import Snap
for sn in ('fire', 'r20'):
    S = Snap(sn); u = S.u32
    print(sn, 'last zone block table at', '%x' % u(0x1671134), 'words 1669120..', ' '.join('%x' % u(0x1669120 + 4 * i) for i in range(8)))
    p = u(0x1671134)
    if S.ok(p, 128): print('  blocks', [('%x' % u(p + 8 * i), '%x' % u(p + 8 * i + 4)) for i in range(14)])
    print('  16 words before', ['%x' % x for x in S.words(p - 64, 16)] if S.ok(p - 64, 64) else '')
