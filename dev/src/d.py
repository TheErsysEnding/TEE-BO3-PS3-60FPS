"""Disassembly out of the cache (build/dis12.txt = the measured program): d.py from to [from to ...]   short form without saving/restoring registers
as module: line(a), rng(a, b), caves are added from the map files of the build"""
import sys, bisect, os, pickle; sys.stdout.reconfigure(encoding='utf8', errors='replace')
P = '@BO3@/build/dis12.txt'; I = P + '.idx'
_t = open(P, 'rb').read()
def _index():
    import re, numpy as np
    b = np.frombuffer(_t, np.uint8); nl = np.flatnonzero(b == 10); st = np.concatenate([[0], nl[:-1] + 1]).astype(np.int64); ad = np.empty(len(st), np.int64)
    for i, s in enumerate(st): ad[i] = int(_t[s:_t.index(b':', s)], 16)
    return ad, st
if os.path.exists(I): _a, _s = pickle.load(open(I, 'rb'))
else: _a, _s = _index(); pickle.dump((_a, _s), open(I, 'wb'))
def line(a):
    i = int(_a.searchsorted(a))
    if i >= len(_a) or _a[i] != a: return ''
    s = _s[i]; return _t[s:_t.index(b'\n', s)].decode().split(':', 1)[1].strip()
def rng(a, b): return [(x, line(x)) for x in range(a, b, 4)]
if __name__ == '__main__':
    A = [int(x, 16) for x in sys.argv[1:]]
    for a, b in zip(A[::2], A[1::2]):
        print('== %x' % a); L = ['%x %s' % (x, l) for x, l in rng(a, b) if l and l != 'nop' and not ('(r1)' in l and l.startswith(('std ', 'ld '))) and l.split()[0] not in ('mflr', 'mtlr')]
        for i in range(0, len(L), 4): print(''.join('%-44s' % l for l in L[i:i + 4]).rstrip())
