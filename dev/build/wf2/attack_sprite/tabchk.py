"""tabchk.py [new|old] [fire|r20c] [frame3|frame1]: runs the table maker (machine code in the PPE interpreter) over a memory copy of the running game + the chip's memory of a recording, then checks every table it wrote against the pictures by brute force
(own decoder of the picture blocks, own reading of the rule; nothing of boxes.py is used):
for every cell, side and picture level: the strip that may be cut away at most, plus what the bilinear filter reads outside of it (also texels of the cells around) must hold only alpha 0.
Writes x/tab_<which>_<snap>.pkl: {element: 8 x 4 entries, word}, {(chip address, columns, rows): entries}"""
import os; os.environ.setdefault('OPENBLAS_NUM_THREADS', '1'); os.environ.setdefault('BUILD', 'bo3zm19s')
import sys, struct, time, collections, pickle, math
A = sys.argv[1:]; WH = A[0] if A else 'new'; SN = A[1] if len(A) > 1 else 'fire'; REC = A[2] if len(A) > 2 else {'fire': 'frame3', 'r20c': 'frame1'}[SN]; sys.argv = ['x']
sys.path[:0] = ['@BO3@/src/ppc', '@BO3@/src', '@BO3@/build/wf2/mem', '@BO3@/build/wf2/fpload']
import numpy as np, ppcrun, partlive as pl
from snapmem import Snap
from frame import Mem
H = '@BO3@/build/wf2/attack_sprite/'; pl.O = H + 'x/obj/'; SRC = {'new': 'build/wf2/attack_sprite/t/trimtab.c', 'old': 'build/wf2/attack_sprite/orig/trimtab.c'}.get(WH, WH); AT, WK = 0xd2f000, 0x2c9e100
PT = 0x14f2780; KM = 1.275
def alpha(C, off, w, h, five):
    """alpha > 0 and alpha * 7 (whole numbers) of a level as arrays, own decoder; off = chip address"""
    bw, bh = (w + 3) // 4, (h + 3) // 4; n = bw * bh * (16 if five else 8); q = np.frombuffer(C.b(0xc0000000 + off, n), np.uint8).reshape(bh, bw, -1)
    if five:
        a0 = q[..., 0].astype(np.int32); a1 = q[..., 1].astype(np.int32); bits = np.zeros((bh, bw), np.uint64)
        for i in range(6): bits |= q[..., 2 + i].astype(np.uint64) << np.uint64(8 * i)
        P = np.zeros((bh, bw, 8), np.int32); P[..., 0] = 35 * a0; P[..., 1] = 35 * a1; hi = a0 > a1
        for i in range(2, 8): P[..., i] = np.where(hi, 5 * ((8 - i) * a0 + (i - 1) * a1), 7 * ((6 - i) * a0 + (i - 1) * a1) if i < 6 else 0 if i == 6 else 35 * 255)
        idx = np.stack([(bits >> np.uint64(3 * i)) & np.uint64(7) for i in range(16)], -1).astype(np.int64)
    else:
        c0 = q[..., 0].astype(np.int32) | q[..., 1].astype(np.int32) << 8; c1 = q[..., 2].astype(np.int32) | q[..., 3].astype(np.int32) << 8; P = np.full((bh, bw, 4), 35 * 255, np.int32); P[..., 3] = np.where(c0 > c1, 35 * 255, 0)
        idx = np.stack([(q[..., 4 + (i >> 2)] >> (2 * (i & 3))) & 3 for i in range(16)], -1).astype(np.int64)
    t = np.take_along_axis(P, idx, -1).reshape(bh, bw, 4, 4).transpose(0, 2, 1, 3).reshape(4 * bh, 4 * bw); return t[:h, :w]
def levels(C, off, w, h, five, mips):
    L = []
    for n in range(mips): L.append(alpha(C, off, w, h, five)); off += ((w + 3) // 4) * ((h + 3) // 4) * (16 if five else 8); w = max(1, w >> 1); h = max(1, h >> 1)
    return L
def prove(L, lc, lr, E, sh):
    """E: 8 entries of (left, right, top, bottom); list of offences (cell, side, level, largest alpha / 255, weight at most)"""
    bad = []
    for n, M in enumerate(L):
        h, w = M.shape; cw, ch = w >> lc, h >> lr
        if cw < 1 or ch < 1: break
        for k in range(1 << lc + lr):
            x0, y0 = (k & (1 << lc) - 1) * cw, (k >> lc) * ch; T = E[k >> sh & 7]
            for i in range(4):
                s = cw if i < 2 else ch; X = T[i] / 128 * s - (KM if n else 0)
                if X <= 0: continue
                c = np.arange(-1, math.ceil(X - .5) + 1); r = np.arange(-1, (ch if i < 2 else cw) + 1)
                if i & 1: c = s - 1 - c
                Z = M[np.ix_((y0 + r) % h, (x0 + c) % w)] if i < 2 else M[np.ix_((y0 + c) % h, (x0 + r) % w)]
                if Z.any(): bad.append((k, 'left right top bottom'.split()[i], n, Z.max() / 35 / 255, T[i], s))
    return bad
def elements(S):
    u = S.u32; ok = lambda a: 0x10000 <= a < 0x40000000 and S.ok(a, 4); ep, sz, en, a, b, q = [u(PT + 24 * 39 + 4 * k) for k in range(6)]; fr = set()
    while ep <= q < ep + sz * en and q not in fr: fr.add(q); q = u(q)
    for i in range(en):
        x = ep + sz * i
        if x in fr: continue
        a = u(x + 0x1c); n = (u(x + 8) >> 16) + (u(x + 8) & 0xffff) + (u(x + 12) >> 16) + (u(x + 12) & 0xffff)
        if not ok(a) or n > 1024: continue
        for j in range(n):
            e = a + 0x21c * j; k = S.u8(e + 0xc8); v = S.u8(e + 0xc9)
            if k > 4 or not v: continue
            o = u(e + 0xe0); yield e, S.cs(u(x), 80), j, ([o] if v == 1 else [u(o + 0x40 * z) for z in range(v)])
def pictures(S, m):
    if not S.ok(m, 40): return []
    t, c = S.u32(m + 28), S.u32(m + 20) & 15; return [S.u32(t + 24 * z + 12) for z in range(c) if S.u32(t + 24 * z) == 0xa0ab1041] if S.ok(t, 24 * c) else []
def machine(S, C, code, PG):
    m = ppcrun.Machine(ppcrun.BASE, snap='@BO3@/logs/snap/' + SN); m.write(AT, code + bytes(-len(code) % 4)); m.write(WK, bytes(32)); pg = sorted(PG); i = 0
    while i < len(pg):
        j = i
        while j + 1 < len(pg) and pg[j + 1] == pg[j] + 1 and j - i < 255: j += 1
        a, n = pg[i] << 12, (j - i + 1) << 12; m.map(a, n); m.write(a, C.b(a, n)); i = j + 1
    m.keep(); return m
def record(S, im): return [S.u32(im + k) for k in (4, 8, 16)]
if __name__ == '__main__':
    code, sym = pl.build('trimtab_' + WH.replace('/', '_').replace('.', '_'), [SRC], {'TRIMW': WK}, AT); S = Snap(SN); C = Mem(REC); EL = list(elements(S)); PIC = {}
    for e, nm, j, ms in EL:
        for m in ms:
            for im in pictures(S, m):
                if S.ok(im, 56): PIC[im] = record(S, im)
    PG = set()
    for off, f, wh in PIC.values():
        if (f & 255) == 0x29: n = (S.u32 and 0) or sum(max(1, ((wh >> 16) >> l) + 3 >> 2) * max(1, ((wh & 0xffff) >> l) + 3 >> 2) * 16 for l in range(f >> 16 & 255)); PG |= set(range(0xc0000000 + off >> 12, (0xc0000000 + off + n + 4095) >> 12))
    PG = {p for p in PG if C.b(p << 12, 4096) is not None}; print(WH, SN, REC, len(code), 'bytes of code;', len(EL), 'sprite elements,', len(PIC), 'colour pictures,', len(PG) >> 8, 'MB of chip memory')
    m = machine(S, C, code, PG); t0 = time.time(); r = m.call(sym['.trim_end'], 0x1234); st = m.r32(WK, 8); print('run: r3 %x, %d instructions, %.1f s; counters: runs %x, sprite elements %x, with table %x, pictures %x, blocks read %d; other registers broken: %s' % (r.r3, r.n, time.time() - t0, *st[1:6], r.abi))
    TAB = {}; PT_ = {}; ch = m.changed(); open(H + 'x/mem_%s_%s.bin' % (os.path.basename(WH).split('.')[0], SN), 'wb').write(b''.join(struct.pack('>2I', e + 0xe4, 0x2c) + m.read(e + 0xe4, 0x2c) for e, *_ in EL)); lo = {}; words = collections.Counter()
    for e, nm, j, ms in EL:
        g = struct.unpack('>16I', m.read(e + 0xe0, 0x40)); words[g[10] & 7, '%x' % (g[10] & ~7)] += 1
        if g[1]: TAB[e] = ([tuple(g[2 + k].to_bytes(4, 'big')) for k in range(8)], g[1], g[10], g[11])
    allowed = sorted([(e + 0xe4, e + 0x110) for e, *_ in EL] + [(WK, WK + 32)]); A0 = np.array([a for a, _ in allowed]); A1 = np.array([b for _, b in allowed]); out = []
    for a, o, n in ch:
        for q in range(len(n)):
            if o[q] != n[q]:
                i = np.searchsorted(A0, a + q, 'right') - 1
                if i < 0 or a + q >= A1[i]: out.append(('%x' % (a + q), o[q], n[q]))
    print('words at +108:', dict(words)); print('bytes written outside of the 44 bytes of the elements and the work memory:', len(out), out[:4])
    # proof
    LV = {}; nb = collections.Counter(); show = {}; B = collections.Counter()
    for e, nm, j, ms in EL:
        if e not in TAB: continue
        E, z, z2, c = TAB[e]; fl = S.u8(e + 0xbc); lc, lr = (S.u8(e + 0xc0), S.u8(e + 0xc1)) if fl & 0x80 else (0, 0); sh = max(0, lc + lr - 3); assert z & 7 == sh and z == z2, (hex(e), hex(z))
        rr = 0
        for mt in ms:
            im, = pictures(S, mt); off, f, wh = PIC[im]; w, h = wh >> 16, wh & 0xffff; five = f >> 8 & 255 == 0x88; key = (im, lc, lr, tuple(E)); cw, ch_ = w >> lc, h >> lr; rr = max(rr, max(cw, ch_) // min(cw, ch_))
            if len(ms) == 1: PT_[off, 1 << lc, 1 << lr] = (E, sh)
            if key in nb: continue
            if im not in LV: LV[im] = levels(C, off, w, h, five, f >> 16 & 255)
            q = prove(LV[im], lc, lr, E, sh); nb[key] = len(q); B['pictures x tables'] += 1; B['with an offence'] += bool(q)
            for k, s, n, a, t, sz in q: B['offences level %s' % ('0' if n == 0 else 'n')] += 1; B['alpha at most ' + ('1/255' if a <= 1.0001 / 255 else '4/255' if a < 4.001 / 255 else '16/255' if a < 16.001 / 255 else 'more')] += 1; show.setdefault((S.cs(S.u32(im), 60), 1 << lc, 1 << lr), []).append((k, s, n, round(a * 255, 1), t, sz))
        assert (z - (0x3f300000 if WH != 'old' else 0x3ef5c288) - sh) >> 23 == rr.bit_length() - 1, (hex(z), rr)
        assert all(l + r_ <= 127 and t + b <= 127 for l, r_, t, b in E), E
    print('proof:', dict(B)); [print('   ', k, len(v), v[:6]) for k, v in sorted(show.items(), key=lambda x: -max(q[3] for q in x[1]))[:14]]
    pickle.dump((TAB, PT_), open(H + 'x/tab_%s_%s.pkl' % (os.path.basename(WH).split('.')[0], SN), 'wb')); print('second run: ', end=''); s0 = {e: m.read(e + 0xe0, 0x40) for e, *_ in EL}; r = m.call(sym['.trim_end'], 1); print('elements changed', sum(m.read(e + 0xe0, 0x40) != v for e, v in s0.items()), ', pictures read again', m.r32(WK + 16) - st[4], ', instructions', r.n)
    m.call(sym['.trim_check']); print('check: differences', m.r32(WK + 28))
