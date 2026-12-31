"""Tries settings of the block-wise depth rejection in the frozen scene (pause menu open): zcx.py variant [variant ...]
Each variant changes a few code words, measures one picture and restores them. Row = ms of the steps where hidden pixels should cost nothing"""
import sys, struct, time; sys.path.insert(0, '@BO3@/src'); sys.stdout.reconfigure(encoding='utf8', errors='replace', line_buffering=True)
from zpass import *
exe = open('@BO3@/build/patch/zm_all.elf', 'rb').read(); old = lambda a: struct.unpack_from('>I', exe, a - 0x10000)[0]
ori = lambda d, s, v: 24 << 26 | s << 21 | d << 16 | v; li = lambda d, v: 14 << 26 | d << 21 | v & 0xffff
LIM10 = lambda f, p: [(0x3c8174, li(4, f)), (0x3c816c, 0x3ca00000), (0x3c8178, ori(5, 5, p))]                      # step 10: li r4,0 / lis r5,0 / ori r5,r5,65535 -> forward, push back
LIM13 = lambda f, p: [(0x3c81f4, ori(4, 4, f)), (0x3c81f8, ori(5, 5, p))]
SC = lambda a, b, c, m=0x1eac: [(0x3cebf4, li(4, a)), (0x3cebf8, li(5, b)), (0x3cebfc, li(6, c)), (0x9089fc, ori(9, 9, m))]
V = {'base': [], 'lim0': LIM10(0, 0) + LIM13(0, 0), 'lim1': LIM10(0x100, 0x100) + LIM13(0x100, 0x100), 'limF': LIM10(0x7fff, 0xffff) + LIM13(0xffff, 0xffff), 'limB': LIM10(0x7fff, 0) + LIM13(0xffff, 0),
     'c0gm': SC(1, 0, 0, 0x1ea4), 'c0gl': SC(0x11, 0, 0, 0x1ea4), 'c0lm': SC(0, 0, 0, 0x1ea4), 'c0ll': SC(0x10, 0, 0, 0x1ea4), 'sc7': SC(7, 0, 0), 'clr': SC(3, 0, 0, 0x1438), 'inv': SC(0, 0, 0, 0x234), 'en0': SC(0, 0, 0, 0x1d84), 'en1': SC(1, 0, 0, 0x1d84)}
def var(v):
    import re
    m = re.fullmatch(r'a([0-9a-f]+)_([0-9a-f]+)b([0-9a-f]+)_([0-9a-f]+)', v)      # aF_PbF_P: limits (hex) in the depth pass and in the main pass
    if m: x = [int(q, 16) for q in m.groups()]; return LIM10(x[0], x[1]) + LIM13(x[2], x[3])
    return V[v]
SHOW = [1, 8, 9, 12, 14, 15, 16, 17, 18, 19, 31, 36]
if __name__ == '__main__':
    f = ftp(); print('%-8s' % '' + ''.join('%9s' % N[i][:8] for i in SHOW))
    for v in sys.argv[1:]:
        P = var(v); assert all(old(a) != 0 for a, w in P); d = read(f, ''.join('code %x %x; ' % p for p in P) + 'wait 600; ')
        if P: a = send(f, ''.join('code %x %x; ' % (a, old(a)) for a, w in reversed(P)) + 'wait 100', 20, 1.5); assert a.count('kernel 00000000') == len(P), a
        O = table(d); print('%-8s' % v + ''.join('%9.2f' % O[i][0][0] if i in O else '%9s' % '-' for i in SHOW))
    f.quit()
