"""t_lists2.py snap n seed [defect]: the two list functions 3e8880 / 3e8d48, old loops against ls_sun / ls_cam (the measured binary): random fields filled up to 1024 figures and 1024 models with copies of usable ones, random 'seen' bytes, limits, kinds; compared: all memory, answer, registers that must be kept"""
import sys; A = sys.argv[1:]; sys.argv = ['x']
from base import *
snap, N, seed = A[0], int(A[1]), int(A[2]); DEF = 'defect' in A; rnd = random.Random(seed)
m = rig(snap, 'main'); m.quiet(); m.option('cleanstack', 1)
P2 = ME + 'p2/'; B = open(P2 + 'r2_lists.bin', 'rb').read(); LO = 0xdb9400
if DEF:                                                                         # deliberate mistake: the byte test in the block of 8 takes bit 5 for number 7 (one word changed)
    import re
    w = list(struct.unpack('>%dI' % (len(B) // 4), B)); q = [i for i, x in enumerate(w) if (x >> 26) == 21 and (x & 0xffff) >> 1 == (2 << 11 | 29 << 6 | 29 << 1) >> 1]; print('rlwinm candidates', len(q)); i = q[3]; w[i] ^= 0x0800; B = struct.pack('>%dI' % len(w), *w)
m.write(LO, B); PL = [(0x3e8954, m.r32(0x3e8954), 0x48000000 | (LO - 0x3e8954) & 0x3fffffc), (0x3e8e30, m.r32(0x3e8e30), 0x48000000 | (LO + 0x38 - 0x3e8e30) & 0x3fffffc)]; assert [x[1] for x in PL] == [0x3a800000, 0x3a600000]
FC, MC, F0, M0 = 0x1bcfa14, 0x1bf461c, 0x1bcfa18, 0x1bf4620; nf, nm = m.r32(FC), m.r32(MC); fr = m.r32(0xe0be58); print(snap, 'figures', nf, 'models', nm)
sb = lambda x: x - 256 if x > 127 else x
def s32(a): return struct.unpack('>i', m.read(a, 4))[0]
def walk(s, c, mat):
    for _ in range(c):
        v = s32(s); s += 4 if v == -2 else 36 if v > -16 else 36 * (-16 - v) + 36
        if v < -80: return 0
        g = m.r32(mat); mat += 4; m.r32(m.r32(g + 4) + 8); m.r32(m.r32(g + 24) + 16); m.read(g + 8, 8)
    return s
def fig_ok(e):
    try:
        s = m.r32(e + 108)
        if not s: return True
        k = struct.unpack('>h', m.read(0x231e868 + 2 * (struct.unpack('>H', m.read(e + 130, 2))[0] + 1537 * sb(m.read(m.r32(e + 116) + 4, 1)[0])), 2))[0]; d = 0x22ce060 + 160 * k if k else m.r32(e + 112); n = m.read(d + 154, 1)[0]; a = m.r32(d + 8)
        if n > 12: return False
        for i in range(n):
            l = sb(m.read(e + 76 + i, 1)[0])
            if l == -1: continue
            if not 0 <= l <= 3: return False
            x = m.r32(a + 4 * i); c = m.read(m.r32(x + 56 + 4 * l) + 32, 1)[0]
            if c > 64: return False
            s = walk(s, c, m.r32(m.r32(x + 72) + 12 * l + 4))
            if not s: return False
        return True
    except Exception: return False
def mod_ok(e):
    try:
        x = m.r32(e + 4); l = m.read(e + 1, 1)[0]; h = struct.unpack('>H', m.read(e + 2, 2))[0]
        if l > 3: return False
        c = m.read(m.r32(x + 56 + 4 * l) + 32, 1)[0]; return c <= 64 and bool(walk(fr + 4 * h, c, m.r32(m.r32(x + 72) + 12 * l + 4)))
    except Exception: return False
FO = [m.read(F0 + 140 * i, 140) for i in range(nf) if fig_ok(F0 + 140 * i)]; MO = [m.read(M0 + 92 * i, 92) for i in range(nm) if mod_ok(M0 + 92 * i)]; print('usable', len(FO), len(MO))
FO2 = [x for x in FO if struct.unpack_from('>I', x, 108)[0]]; print('figures with surfaces', len(FO2))
sm = [x for x in MO if m.r32(struct.unpack_from('>I', x, 4)[0] + 124) & 0x40000]; print("small models", len(sm)); print("limits", [m.r32(0x1bc9b04 + 4 * i) for i in range(33, 60)])
OWN = {a + i for a, o, w in PL for i in range(4)}
def mem(): return {a + i: b[i] for a, o, b in m.changed() for i in range(len(b)) if o[i] != b[i] and a + i not in OWN}
bad = 0; wr = full = 0; t0 = time.time(); ns = [0, 0]; lim = 0; abi = 0
for it in range(N):
    m.reset(); cn = rnd.choice((0, 1, 7, 8, 9, 15, 16, 17, rnd.randrange(1025), rnd.randrange(1025), 1023, 1024)); cm = rnd.choice((0, 1, 7, 8, 9, 31, 33, rnd.randrange(1025), rnd.randrange(1025), 1023, 1024))
    p = rnd.choice((0, .02, .1, .5, 1)); ty = rnd.choice((0, 1, 6, 8, 11, 15)); sun = rnd.random() < .4; k = rnd.randrange(2) if sun else rnd.randrange(4); v = k + 1 if sun else k + 3; ty = 1 if sun else ty
    f = bytearray(b''.join(rnd.choices(FO2 if FO2 and rnd.random() < .8 else FO, k=cn)))
    for i in range(cn):
        b = 140 * i
        if rnd.random() < .5: f[b + 134] = rnd.choice((255, ty, ty, 0, 1, 8, 200))
        if rnd.random() < .5: f[b + 136] = rnd.getrandbits(8)
        if rnd.random() < .4: f[b + 128:b + 130] = struct.pack('>H', rnd.randrange(0, 200))
        if rnd.random() < .1: f[b + 108:b + 112] = bytes(4)
        if rnd.random() < .1: f[b + 76 + rnd.randrange(6)] = 255
    g = bytearray(b''.join(rnd.choices(MO, k=cm)))
    for i in range(cm):
        if rnd.random() < .5: g[92 * i + 85] = rnd.choice((255, ty, ty, 0, 1, 8, 200))
    if f: m.write(F0, bytes(f))
    if g: m.write(M0, bytes(g))
    m.w32(FC, cn); m.w32(MC, cm); seen_ = lambda n: bytes(rnd.getrandbits(8) & 0xfe | (rnd.random() < p) for _ in range(n)); m.write(0x1bf2a18 + v * 1024, seen_(1024)); m.write(0x1c0b620 + v * 1024, seen_(1024))
    tab = 4 * (k * 4 + 33) if sun else 4 * (3 * k + 41 + (0))
    tab = (4 * (4 * k + 33)) if sun else 4 * (3 * k + 41); RL = m.r32(0x1bc9b04 + tab); L = rnd.choice((0, 1, 2, 5, 30, 200, 1000, None)); L = L if L is None else min(L, RL)
    if L is not None: m.w32(0x1bc9b04 + tab, L); 
    st = [(a, b) for a, o, b in m.changed()]
    a = (k,) if sun else (m.r32(0xe0be58) + 0x1000, k, ty); out = []
    for new in (0, 1):
        for x, o, w in PL: m.w32(x, w if new else o)
        x = m.call(0x3e8880 if sun else 0x3e8d48, *a, check=False); out.append((x.stop, x.r3 & M32, mem(), list(x.abi))); ns[new] += x.n
        if new == 0:
            m.reset()
            for q, b in st: m.write(q, b)
    abi += bool(out[1][3]) and out[1][3] != out[0][3]
    if out[0] != out[1]:
        bad += 1
        if bad < 6: d = sorted(q for q in set(out[0][2]) | set(out[1][2]) if out[0][2].get(q) != out[1][2].get(q)); print('WRONG', it, 'sun' if sun else 'cam', k, 'n', cn, cm, 'p', p, 'limit', L, out[0][:2], out[1][:2], len(d), ['%x' % q for q in d[:6]], out[0][3], out[1][3], m.where(x)[:160] if x.stop != 'ret' else '')
    print("  ", "sun" if sun else "cam", k, "ty", ty, "n", cn, cm, "p", p, "L", L, "->", m.r32(0x1bc9bd4 + tab), "out", len(out[0][2]), out[0][0])
    lim += out[0][0] != 'ret'; base_ = m.r32(0x1bc9ca4 + tab); e = m.r32(0x1bc9bd4 + tab); wr += e; full += L is not None and e == L and L > 0
print('%s: %d calls, WRONG %d, registers %d, did not end %d; entries written %d (%.0f per call), list full %d times; instructions %d -> %d; %.0f s' % (snap, N, bad, abi, lim, wr, wr / N, full, ns[0] // N, ns[1] // N, time.time() - t0)); m.close()
