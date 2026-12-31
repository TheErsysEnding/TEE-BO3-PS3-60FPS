"""dz.py from to [from to ..] [-n columns]: disassembly of zm_t35s.elf (our build); names of our parts are added; f:addr = whole function"""
import sys, re, bisect, json, mmap, numpy as np
sys.path.insert(0, '@BO3@/src')
O = '@BO3@/build/wf1/r2_waitdraw/t/'
_f = open(O + 'dz.txt', 'rb'); _t = mmap.mmap(_f.fileno(), 0, access=mmap.ACCESS_READ)
_a = np.load(O + 'dz_a.npy', mmap_mode='r'); _s = np.load(O + 'dz_s.npy', mmap_mode='r')
def line(a):
    i = int(np.searchsorted(_a, a))
    if i >= len(_a) or _a[i] != a: return ''
    s = int(_s[i]); return _t[s:_t.find(b'\n', s)].decode()
SYM = {}
SAVED = {'r%d' % i for i in range(14, 32)} | {'f%d' % i for i in range(14, 32)} | {'r0', 'r2'}
_J = json.load(open('@BO3@/build/patch/zm_t35s.parts.json'))
for k, q in _J['parts'].items():
    for n, v in (q.get('sym') or {}).items(): SYM.setdefault(int(v, 16) if isinstance(v, str) else v, k + ':' + n)
if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf8', errors='replace'); A = sys.argv[1:]; n = 4; full = '-f' in A; A = [x for x in A if x != '-f']
    if '-n' in A: i = A.index('-n'); n = int(A[i + 1]); del A[i:i + 2]
    R = []
    if any(x.startswith('f:') for x in A):
        from elfppc import Elf; E = Elf('@BO3@/build/patch/zm_t35s.elf')
    i = 0
    while i < len(A):
        if A[i].startswith('f:'): s = int(A[i][2:], 16); R.append((s, E.fend(s))); i += 1
        else: R.append((int(A[i], 16), int(A[i + 1], 16))); i += 2
    for a, b in R:
        print('== %x' % a); L = []
        for x in range(a, b, 4):
            l = line(x)
            if not full:
                l = re.sub(r' # [0-9a-f]+$', '', l)
                if l in ('nop', '') or ('(r1)' in l and l.startswith(('std ', 'ld ', 'stfd ', 'lfd ')) and l.split(',')[0].split()[1] in SAVED) or l.split()[0] in ('mflr', 'mtlr'):
                    if x in SYM: L.append('--%s' % SYM[x])
                    continue
            if x in SYM: L.append('--%s' % SYM[x])
            L.append('%x %s' % (x, l))
        for i in range(0, len(L), n): print(''.join('%-38s' % l for l in L[i:i + n]).rstrip())
