"""tabrnd2.py [seed] [source]: SECOND FORM: the table maker on made up pictures, grids and flags, checked by the brute force proof of tabchk.py; then the special cases: off / on, picture exchanged while off, material that must not take part any more, bytes used by somebody else, unknown program, remap, streamed picture, flag 80 off with a grid"""
import os; os.environ.setdefault('OPENBLAS_NUM_THREADS', '1'); os.environ.setdefault('BUILD', 'bo3zm19s')
import sys, random, struct, collections; A = sys.argv[1:]; seed = int(A[0]) if A else 1; SRCX = A[1] if len(A) > 1 else 'build/wf2/attack_sprite/t2/trimtab.c'; sys.argv = ['x', 'new', 'fire']
from tabchk2 import *
from tabchk2 import prove2, entry
rnd = random.Random(seed); code, sym = pl.build('trimrnd', [SRCX], {'TRIMW': WK}, AT); S = Snap('fire'); EL = list(elements(S)); OLD = 'FACTOR 0x3ef5' in open('@BO3@/' + SRCX).read()
class Chip:                                                         # made up chip memory, 4 MB at the place CH
    def __init__(s): s.d = bytearray(4 << 20)
    def b(s, a, n): o = a - 0xc0000000 - CH; return bytes(s.d[o:o + n])
CH = 0x01000000; cm = Chip(); m = ppcrun.Machine(ppcrun.BASE, snap='@BO3@/logs/snap/fire'); m.write(AT, code + bytes(-len(code) % 4)); m.write(WK, bytes(32)); m.map(0xc0000000 + CH, 4 << 20)
PIC = {}; good = {}
for e, nm, j, ms in EL:
    for mt in ms:
        q = pictures(S, mt); good[mt] = len(q) == 1 and S.ok(q[0], 56)
        if good[mt]: PIC[q[0]] = None
def block(five, kind):
    r = rnd.random()
    if five:
        if kind > .75 and r < .9: q = rnd.choice([0, 1, 1, 2, 2, 4, 5, 8, 9, 18, 19, 42, 43, 127, 128]); a = bytes([rnd.choice([0, q]), q]) + bytes(rnd.choice([0, 0, rnd.randrange(256)]) for _ in range(6)); return a + bytes(rnd.randrange(256) for _ in range(8))
        if kind < .5 and r < .93 or kind >= .5 and r < .5: a = bytes([0, rnd.choice([0, 0, 255, 3])]) + bytes(6) if rnd.random() < .7 else bytes([0, 5]) + bytes([0xb6, 0x6d, 0xdb] * 2)      # empty: all texels number 0 = 0, or all texels number 6 (= 0 in the short form)
        elif r < .97: a = bytes([rnd.choice([0, 0, 1, 1, 255, rnd.randrange(256)]), rnd.choice([0, 0, 1, 1, 255, rnd.randrange(256)])]) + bytes(rnd.choice([0, 0, 0, rnd.randrange(256)]) for _ in range(6))
        else: a = bytes(rnd.randrange(256) for _ in range(8))
        return a + bytes(rnd.randrange(256) for _ in range(8))
    if kind < .5 and r < .93 or kind >= .5 and r < .5: return bytes([0, 0, rnd.randrange(256), 255]) + b'\xff' * 4      # color 0 <= color 1, all texels number 3
    if r < .97: return bytes([0, 0, 0, 255]) + bytes(rnd.choice([255, 255, 255, rnd.randrange(256)]) for _ in range(4))
    return bytes(rnd.randrange(256) for _ in range(8))
o = 0; ims = sorted(PIC)
for im in ims:
    while 1:
        w, h = 1 << rnd.randrange(3, 9), 1 << rnd.randrange(3, 9); five = rnd.random() < .6; mips = rnd.randrange(1, max(w, h).bit_length() + 1); n = sum(max(1, (w >> l) + 3 >> 2) * max(1, (h >> l) + 3 >> 2) for l in range(mips)) * (16 if five else 8)
        if o + n < 4 << 20: break
        o = rnd.randrange(0, 64) * 128 if o + 1000 > 4 << 20 else o; o = 0 if o + n >= 4 << 20 and w * h < 4096 else o
        if o + n < 4 << 20: break
    kind = rnd.random(); p = o
    for l in range(mips):
        for _ in range(max(1, (w >> l) + 3 >> 2) * max(1, (h >> l) + 3 >> 2)): cm.d[p:p + (16 if five else 8)] = block(five, kind); p += 16 if five else 8
    PIC[im] = (CH + o, 0x29 | (0x88 if five else 0x86) << 8 | mips << 16, w << 16 | h); o = p + 127 & ~127
if o > 4 << 20: raise SystemExit('too much')
m.write(0xc0000000 + CH, bytes(cm.d))
for im, (a, f, wh) in PIC.items(): m.w32(im + 4, a, f); m.w32(im + 16, wh)
G = {}
for e, *_ in EL:
    lc, lr = rnd.choice([0, 0, 1, 1, 2, 2, 3, 3, 4, 5]), rnd.choice([0, 0, 1, 1, 2, 2, 3, 3, 4, 5]); on = rnd.random() < .9; b = bytearray(S.rd(e + 0xbc, 8)); b[0] = b[0] | 0x80 if on else b[0] & 0x7f; b[4], b[5] = lc, lr; m.write(e + 0xbc, bytes(b)); G[e] = (lc, lr) if on else (0, 0)
m.keep(); r = m.call(sym['.trim_end'], 7); assert r.r3 == 7 and not r.abi; st = m.r32(WK, 8); print('seed', seed, 'counters: elements %x, with table %x, pictures %x' % st[2:5])
def tables():
    T = {}
    for e, *_ in EL:
        g = struct.unpack('>16I', m.read(e + 0xe0, 0x40))
        if g[1]: T[e] = ([tuple(g[2 + k].to_bytes(4, 'big')) for k in range(8)], g[1], g[10])
    return T
def check(T, tx):
    LV = {}; seen = {}; C = collections.Counter(); bad = []; full = 0
    for e, nm, j, ms in EL:
        if e not in T: continue
        E, z, z2 = T[e]; lc, lr = G[e]; sh = max(0, lc + lr - 3)
        if not (OLD or (z & 0xff == ((35 - lc - lr) if lc + lr > 3 else ((1 << 3 - lc - lr) - 1) << 5 | 3 - lc - lr) and lc <= 4 and lr <= 4 and lc + lr <= 6)): bad.append((hex(e), 'grid', lc, lr)); continue
        if not all(l + r_ <= 127 and t + b <= 127 for l, r_, t, b in E): bad.append((hex(e), 'turned over', E)); continue
        for mt in ms:
            im, = pictures(S, mt); a, f, wh = PIC[im]; w, h = wh >> 16, wh & 0xffff; key = (im, lc, lr, tuple(E)); assert w >> lc >= 8 and h >> lr >= 8
            if key in seen: continue
            if im not in LV: LV[im] = levels(cm, a, w, h, f >> 8 & 255 == 0x88, f >> 16 & 255)
            q = prove2(LV[im], lc, lr, E, z); seen[key] = 1; C['tables'] += 1; C['offences'] += bool(q); C['cuts'] += sum(map(sum, E)) > 0
            if q: bad.append((hex(e), im, w, h, lc, lr, q[:2]))
    print(tx, dict(C), 'wrong', len(bad), bad[:3]); return len(bad)
T1 = tables(); check(T1, 'random pictures:')
# how sharp are the tables: one step more on any side must be found by the proof in many cases
if not OLD:
    n = k = 0; LV = {}
    for e, nm, j, ms in EL[::7]:
        if e not in T1 or len(ms) > 1: continue
        E, z, z2 = T1[e]; lc, lr = G[e]; im, = pictures(S, ms[0]); a, f, wh = PIC[im]; w, h = wh >> 16, wh & 0xffff; LV.setdefault(im, levels(cm, a, w, h, f >> 8 & 255 == 0x88, f >> 16 & 255)); i = rnd.randrange(8); q = rnd.randrange(4); F = [list(x) for x in E]; F[i][q] = min(127, F[i][q] + max(2, 2 * 128 // (w >> lc if q < 2 else h >> lr))); n += 1; k += bool(prove2(LV[im], lc, lr, F, z))
    print('deliberate mistake (one edge about 2 texels too far): %d of %d tables found' % (k, n))
if OLD: raise SystemExit
s0 = {e: m.read(e + 0xe0, 0x40) for e, *_ in EL}; same = lambda: sum(m.read(e + 0xe0, 0x40) != v for e, v in s0.items())
m.call(sym['.trim_set'], 0); a1 = sum(m.r32(e + 0xe4) != 0 for e in s0); m.call(sym['.trim_end'], 1); a2 = sum(m.r32(e + 0xe4) != 0 for e in s0); m.call(sym['.trim_set'], 1); print('off: tables left', a1, '; a run while off:', a2, '; on again, elements that differ:', same())
# a picture leaves (streamed / format), a material gets another state: no table may stay, also not after off / on
one = [(e, ms[0]) for e, nm, j, ms in EL if e in T1 and len(ms) == 1]; used = collections.defaultdict(list)
for e, nm, j, ms in EL:
    for mt in ms:
        if good[mt]: used[pictures(S, mt)[0]].append(e)
L = sorted({pictures(S, mt)[0] for e, mt in one}); L = rnd.sample(L, min(12, len(L))); what = ['streamed', 'remap', 'format', 'size', 'cube', 'uncompressed']; gone = {}
for i, im in enumerate(L):
    k = what[i % 6]; a, f, wh = PIC[im]
    if k == 'streamed': m.w32(im + 28, S.u32(im + 28) | 1 << 17); m.w32(im + 4, a ^ 128)       # another place at the same time (the check number looks at place, format, size)
    if k == 'remap': m.w32(im + 12, 0xaae4 ^ 0x100 | 1 << 16); m.w32(im + 4, a ^ 128)
    if k == 'format': m.w32(im + 8, f & ~0xff00 | 0xa600)
    if k == 'size': m.w32(im + 16, wh + 4)
    if k == 'cube': m.w32(im + 8, f | 4)
    if k == 'uncompressed': m.w32(im + 8, f & ~0xff00 | 0x8500)
    gone.update((e, k) for e in used[im])
m.call(sym['.trim_end'], 1); b1 = collections.Counter(k for e, k in gone.items() if m.read(e + 0xe4, 0x2c) != bytes(0x2c)); m.call(sym['.trim_set'], 0); m.call(sym['.trim_set'], 1); b2 = collections.Counter(k for e, k in gone.items() if m.r32(e + 0xe4)); print('pictures that must not be used any more: elements', len(gone), 'with something left', dict(b1), 'with a table after off / on', dict(b2), '; other elements changed', sum(m.read(e + 0xe0, 0x40) != v for e, v in s0.items() if e not in gone))
for im in L: a, f, wh = PIC[im]; m.w32(im + 4, a, f, S.u32(im + 12)); m.w32(im + 16, wh); m.w32(im + 28, S.u32(im + 28))
m.call(sym['.trim_end'], 1); print('put back: elements that differ', same())
# exchanged while switched off
im = L[0]; a, f, wh = PIC[im]; b0 = bytes(cm.d); m.call(sym['.trim_set'], 0); q = next(i for i in ims if PIC[i][1] == f and i != im) if any(PIC[i][1] == f and i != im for i in ims) else None
other = rnd.choice([i for i in ims if i != im]); P0 = PIC[im]; PIC[im] = PIC[other]; m.w32(im + 4, *PIC[im][:2]); m.w32(im + 16, PIC[im][2]); m.call(sym['.trim_end'], 1); z = sum(m.r32(e + 0xe4) != 0 for e in s0); m.call(sym['.trim_set'], 1); T2 = tables(); print('picture exchanged while off: tables while off', z, end='; '); check(T2, 'afterwards:')
# someone else uses the bytes; unknown program; stencil; depth
m = ppcrun.Machine(ppcrun.BASE, snap='@BO3@/logs/snap/fire'); m.write(AT, code + bytes(-len(code) % 4)); m.write(WK, bytes(32)); m.map(0xc0000000 + CH, 4 << 20); m.write(0xc0000000 + CH, bytes(cm.d)); PIC[im] = P0
for i, (a, f, wh) in PIC.items(): m.w32(i + 4, a, f); m.w32(i + 16, wh)
for e, (lc, lr) in G.items(): b = bytearray(S.rd(e + 0xbc, 8)); b[0] |= 0x80; b[4], b[5] = lc, lr; m.write(e + 0xbc, bytes(b))
u = {}
for e, mt in rnd.sample(one, 40): k = rnd.choice(range(0xe4, 0x120, 4)); m.w32(e + k, 0x7b if k == 0x108 else 1); u[e] = m.read(e + 0xe0, 0x40)
mats = rnd.sample(sorted({mt for e, mt in one}), 12); dead = {}
for i, mt in enumerate(mats):
    tab, ts, st_ = S.u32(mt + 16), S.u32(mt + 24), S.u32(mt + 36); k0 = [k for k in range(37) if S.u8(tab + k) != 255 and S.ok(S.u32(ts + 12 + 4 * k), 24)][-1]; bb = S.u8(tab + k0)
    if i % 3 == 0: m.w32(st_ + 8 * bb + 4, S.u32(st_ + 8 * bb + 4) | (1 if i & 1 else 0x40)); dead[mt] = 'state'
    if i % 3 == 1: m.w32(st_ + 8 * bb, S.u32(st_ + 8 * bb) & ~0x1800 | 0x1000); dead[mt] = 'alpha test'
    if i % 3 == 2: m.w32(st_ + 8 * bb, S.u32(st_ + 8 * bb) ^ 0x7); dead[mt] = 'blend'
D2 = {S.u32(mt + 36): k for mt, k in dead.items()}
m.keep(); m.call(sym['.trim_end'], 1); print('bytes used by somebody else: changed', sum(m.read(e + 0xe0, 0x40) != v for e, v in u.items()), 'of', len(u), '; materials with another state that got a table:', sum(m.r32(e + 0xe4) != 0 for e, nm, j, ms in EL if e not in u and any(mt in dead for mt in ms)), 'of', sum(any(mt in dead for mt in ms) for e, nm, j, ms in EL))
nm8 = {}; p = S.u32
def name_of(mt):
    tab, ts = p(mt + 16), p(mt + 24); return [p(p(p(ts + 12 + 4 * k) + 16)) for k in range(37) if S.u8(tab + k) != 255 and S.ok(p(ts + 12 + 4 * k), 24)]
x = name_of(mats[1])[-1]; old = m.read(x + 19, 8); m.write(x + 19, b'84eaf22b'); m.write(WK, bytes(32)); [m.write(e + 0xe4, bytes(0x3c)) for e, *_ in EL]; m.call(sym['.trim_end'], 1); al = [(e, any(x in name_of(mt) for mt in ms if good[mt])) for e, nm, j, ms in EL]; print('program with an unknown name (%s -> 84eaf22b): tables among its elements %d of %d, others with a table %d' % (old.decode(), sum(m.r32(e + 0xe4) != 0 for e, q in al if q), sum(q for e, q in al), sum(m.r32(e + 0xe4) != 0 for e, q in al if not q)))
