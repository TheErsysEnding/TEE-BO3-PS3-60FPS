"""all loaded materials (pool of 40 byte entries) that have technique type 2 (used by the 2D commands): which switch on the stencil test themselves"""
import sys, collections; from hudfind import *
m = S('fire')
def cs(p):
    z = m.rd(p, 96) if p and p < 0x40000000 else None
    if not z: return None
    k = z.find(b'\0'); t = z[:k] if k > 0 else b''
    return t.decode('latin1') if t and all(32 < c < 127 for c in t) else None
a0 = 0x13815c8; lo = a0
def ok(a):
    n = m.u(a); return n is not None and 0x10000 < n < 0x40000000 and cs(n) is not None
miss = 0
while miss < 64:
    lo -= 40
    miss = 0 if ok(lo) else miss + 1
hi = a0; miss = 0
while miss < 64:
    hi += 40
    miss = 0 if ok(hi) else miss + 1
N = 0; T2 = 0; H = []; ST = collections.Counter()
for a in range(lo, hi, 40):
    if not ok(a): continue
    N += 1; W = [m.u(a + 4 * k) for k in range(10)]
    e = m.rd(W[4], 40) if W[4] else None
    if e is None or e[2] == 255: continue
    ts = W[6]; t = m.u(ts + 12 + 8) if ts and m.u(ts) is not None else 0
    b0, b1 = m.u(W[9] + 8 * e[2]), m.u(W[9] + 8 * e[2] + 4); T2 += 1; ST[(b1 or 0) & 0xff] += 1
    if (b1 or 0) & 0xc0: H.append((cs(W[0]), '%x' % a, '%x %x' % (b0, b1), 'technique %x' % (t or 0)))
print('pool %x..%x materials %d with type 2: %d, low byte of the second state word' % (lo, hi, N, T2), {('%x' % k): v for k, v in ST.most_common(12)}); print(len(H), 'with stencil test'); [print('  ', h) for h in H[:60]]
