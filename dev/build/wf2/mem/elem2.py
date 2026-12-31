"""elem2.py: sprite elements (types 0..4) -> materials -> programs, blend state, colour picture: which could get a box table"""
import sys, collections; sys.argv = ['x'] + (sys.argv[1:] or ['fire'])
from elem import *
def mat(x):
    w = [S.u32(x + 4 * i) for i in range(10)]; nt = w[5] >> 0 & 0xffff
    return w
def imgs(x):
    """textures of a material: (hash, image)"""
    a, e = S.u32(x + 28), S.u32(x + 32)
    if not S.ok(a) or e <= a and not S.ok(e): return []
    n = (e - a) // 24 if S.ok(e) and e > a else 0
    return [(S.u32(a + 24 * i), S.u32(a + 24 * i + 12)) for i in range(min(n, 32))]
T = collections.Counter(); used = collections.Counter(); el = []
for x, k, e in E:
    ty = S.u8(e + 0xc8) if hasattr(S, 'u8') else bytes(S.rd(e + 0xc8, 1))[0]; v = bytes(S.rd(e + 0xc9, 1))[0]; o = S.u32(e + 0xe0)
    if ty > 4 or not v: continue
    ms = [o] if v == 1 else [S.u32(o + 0x40 * i) for i in range(v)] if S.ok(o) else []
    el.append((x, k, e, ty, ms))
if __name__ == '__main__':
    print('sprite elements', len(el)); seen = {}
    for x, k, e, ty, ms in el[:12]:
        print('%x %s element %d type %d cells %s' % (e, S.cs(S.u32(x))[:50], k, ty, bytes(S.rd(e + 0xbc, 12)).hex()))
        for m in ms: print('     material %x %s' % (m, S.cs(S.u32(m))[:50]), 'state', ' '.join('%08x' % w for w in S.words(S.u32(m + 36), 4)), 'pictures', ' '.join('%08x:%x' % t for t in imgs(m)))
    done = set(); n = 0
    for x, k, e, ty, ms in el:
        for m in ms:
            for h, i in imgs(m):
                if i in done or not S.ok(i): continue
                done.add(i)
                if n < 14: print('image %x' % i, S.cs(S.u32(i))[:50] if S.ok(S.u32(i)) else '?', ' '.join('%08x' % w for w in S.words(i, 24))); n += 1
    print('pictures used', len(done))
