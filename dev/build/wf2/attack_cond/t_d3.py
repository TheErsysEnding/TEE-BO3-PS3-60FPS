"""t_d3.py: details: state words behind the list, and the first differences of the bad random lists"""
from t_d2 import *
import glob
m, c = machine('r20'); g = m.r32(0x1947d00); vp = m.r32(g + 0xda2cc); lst = m.r32(vp + 1888); base = m.read(lst, 0x4000)
for v in ('game', 'mine'):
    once(m, c, lst, vp, v, base); print(v, 'state', ['%x' % m.r32(0x195ae70 + o) for o in (1144, 1148, 1152, 1156)], m.read(0x195af20, 0x58).hex(' ', 4))
nm = lambda x: x if isinstance(x, str) else None
def dif(a, b):
    o = []
    if len(a) != len(b) or isinstance(a[0], str) or isinstance(b[0], str): return ['other kind', str(a)[:80], str(b)[:80]]
    if a[0] != b[0]: o.append('primitive')
    for i, n in ((1, 'state'), (2, 'constants')):
        A, B = dict(a[i]), dict(b[i]); q = [(k, A.get(k), B.get(k)) for k in sorted(set(A) | set(B)) if A.get(k) != B.get(k)]
        if q: o.append(n + ' ' + ' '.join('%x:%s/%s' % (k, '%x' % x if x is not None else '-', '%x' % y if y is not None else '-') for k, x, y in q[:12]))
    for i, n in ((3, 'corners'), (4, 'number'), (5, 'inline'), (6, 'stencil')):
        if a[i] != b[i]: o.append(n)
    return o
for f in sorted(glob.glob(H + 'out/bad_*.bin')):
    sn = f.split('_')[-2]
    if sn != 'r20': continue
    blob = open(f, 'rb').read(); A = once(m, c, lst, vp, 'game', blob); B = once(m, c, lst, vp, 'mine', blob); a, b = visible(A[1]), visible(B[1]); print(f[-20:], len(a), len(b), 'work', B[2][:3]); n = 0
    if len(a) == len(b):
        for i, (x, y) in enumerate(zip(a, b)):
            if x != y: print('   draw', i, dif(x, y)); n += 1
            if n > 6: break
    else:
        import difflib
        s = difflib.SequenceMatcher(None, [hash(str(x)) for x in a], [hash(str(x)) for x in b], autojunk=False)
        for t, i, j, k, l in s.get_opcodes():
            if t != 'equal': print('   ', t, i, j, k, l, [(x[0], len(x)) for x in a[i:j]][:5], [(x[0]) for x in b[k:l]][:5], dif(a[i], b[k]) if i < j and k < l else '')
m.close()
