"""All depth, stencil and rejection states at the first draw of every step and how often they differ inside it: zstate.py name"""
import sys, collections; sys.path.insert(0, '@BO3@/src'); sys.stdout.reconfigure(encoding='utf8', errors='replace')
from cmddraw import *
N = {0x328: 'sten', 0x32c: 'smask', 0x330: 'sfunc', 0x334: 'sref', 0x338: 'sfmask', 0x33c: 'fail', 0x340: 'zfail', 0x344: 'zpass', 0x348: 'two', 0x34c: 'bmask', 0x350: 'bfunc', 0x354: 'bref', 0x358: 'bfmask', 0x35c: 'bfail', 0x360: 'bzfail', 0x364: 'bzpass', 0x380: 'dbounds', 0x384: 'dbmin', 0x388: 'dbmax',
     0xa6c: 'zfunc', 0xa70: 'zmask', 0xa74: 'ztest', 0x304: 'atest', 0x308: 'afunc', 0x30c: 'aref', 0x1d60: 'shctl', 0x1ea4: 'zc0', 0x1ea8: 'zc1', 0x1eac: 'sc', 0x1d84: 'zcen', 0x1d78: 'zmm', 0x394: 'zclipmin', 0x398: 'zclipmax', 0xa28: 'zoff', 0xa38: 'zscale', 0x324: 'cmask', 0x1d7c: 'aa', 0x1d80: 'scomp', 0x208: 'sfmt', 0x214: 'zeta', 0x22c: 'zpitch', 0x20c: 'cpitch', 0x210: 'color', 0x1e98: 'cond', 0x1fc0: 'fdiv', 0xa1c: 'zsync', 0x1fec: 'packer', 0x1fe8: 'npt', 0x2b8: 'winoff', 0x2bc: 'wcliptype', 0x2c0: 'wch', 0x2c4: 'wcv', 0x8c0: 'sch', 0x8c4: 'scv', 0x1d88: 'shwin', 0x3b0: 'dither', 0x1820: 'idx', 0x1830: 'cullf', 0x1834: 'ff', 0x183c: 'cullen'}
if __name__ == '__main__':
    m = Mem(sys.argv[1]); want = [int(x) for x in sys.argv[2:]] or [8, 9, 11, 12, 13, 14, 15, 16, 17, 18, 31, 36]
    for s in want:
        D = list(draws(m, s)); C = collections.defaultdict(collections.Counter)
        for d in D:
            for a, n in N.items(): C[n][d['G'].get(a)] += 1
        print('==', s, NAMES[s], len(D)); print('   ', ' '.join('%s=%s' % (n, '/'.join('%s%s' % ('-' if v is None else '%x' % v, '' if len(c) == 1 else ':%d' % k) for v, k in c.most_common(4))) for n, c in C.items() if not (len(c) == 1 and None in c)))
