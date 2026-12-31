"""tabchk2.py [new|old|source] [fire|r20c] [frame3|frame1]: tabchk.py for the SECOND FORM of the tables (brightness levels, shared words found by turning the cell number).
Runs the machine code of the table maker over a memory copy + the chip's memory of a recording, then proves every table by brute force: own decoder, own reading of what the job does with the word at +e4.
Writes x/tab2_<which>_<snap>.pkl and x/mem2_<which>_<snap>.bin"""
import os; os.environ.setdefault('OPENBLAS_NUM_THREADS', '1'); os.environ.setdefault('BUILD', 'bo3zm19s')
import sys; A2 = sys.argv[1:]; sys.argv = ['x', 'new'] + A2[1:]
from tabchk import *
LIM = (0, 1, 2, 4, 8, 18, 42, 127); W2 = A2[0] if A2 else 'new'; SRC2 = {'new': 'build/wf2/attack_sprite/t2/trimtab.c', 'old': 'build/wf2/attack_sprite/orig2/trimtab.c'}.get(W2, W2); TAG = os.path.basename(W2).split('.')[0]
def entry(z, k, al):
    """as the job does it: word at +e4, cell, alpha of the sprite's colour (0..255) -> number of the word"""
    lv = z >> 5 & 7; r = z & 31; return ((k << r | k >> (32 - r)) & 0xffffffff & 7) + min(32 if not al else 8 - al.bit_length(), lv)
def prove2(L, lc, lr, E, z):
    """offences: (cell, brightness level, side, picture level, largest alpha * brightness, cut, size)"""
    bad = []
    for l in range((z >> 5 & 7) + 1):
        am = (1 << 8 - l) - 1 if l else 255; lim = LIM[l] * 35
        for n, M in enumerate(L):
            h, w = M.shape; cw, ch = w >> lc, h >> lr
            if cw < 1 or ch < 1: break
            for k in range(1 << lc + lr):
                x0, y0 = (k & (1 << lc) - 1) * cw, (k >> lc) * ch; T = E[entry(z, k, am)]
                for i in range(4):
                    s = cw if i < 2 else ch; X = T[i] / 128 * s - (KM if n else 0)
                    if X <= 0: continue
                    c = np.arange(-1, math.ceil(X - .5) + 1); r = np.arange(-1, (ch if i < 2 else cw) + 1)
                    if i & 1: c = s - 1 - c
                    Z = M[np.ix_((y0 + r) % h, (x0 + c) % w)] if i < 2 else M[np.ix_((y0 + c) % h, (x0 + r) % w)]
                    if (Z > lim).any(): bad.append((k, l, 'left right top bottom'.split()[i], n, Z.max() / 35 / 255 * am / 255, T[i], s))
    return bad
if __name__ == '__main__':
    code, sym = pl.build('trimtab2_' + TAG, [SRC2], {'TRIMW': WK}, AT); S = Snap(SN); C = Mem(REC); EL = list(elements(S)); PIC = {}
    for e, nm, j, ms in EL:
        for m in ms:
            for im in pictures(S, m):
                if S.ok(im, 56): PIC[im] = record(S, im)
    PG = set()
    for off, f, wh in PIC.values():
        if (f & 255) == 0x29: n = sum(max(1, ((wh >> 16) >> l) + 3 >> 2) * max(1, ((wh & 0xffff) >> l) + 3 >> 2) * 16 for l in range(f >> 16 & 255)); PG |= set(range(0xc0000000 + off >> 12, (0xc0000000 + off + n + 4095) >> 12))
    PG = {p for p in PG if C.b(p << 12, 4096) is not None}; print(W2, SN, REC, len(code), 'bytes of code;', len(EL), 'sprite elements,', len(PIC), 'colour pictures,', len(PG) >> 8, 'MB of chip memory')
    m = machine(S, C, code, PG); t0 = time.time(); r = m.call(sym['.trim_end'], 0x1234); st = m.r32(WK, 8); print('run: r3 %x, %d instructions, %.1f s; counters: runs %x, sprite elements %x, with table %x, pictures %x, blocks read %d; other registers broken: %s' % (r.r3, r.n, time.time() - t0, *st[1:6], r.abi))
    TAB = {}; PT_ = {}; ch = m.changed(); open(H + 'x/mem2_%s_%s.bin' % (TAG, SN), 'wb').write(b''.join(struct.pack('>2I', e + 0xe4, 0x2c) + m.read(e + 0xe4, 0x2c) for e, *_ in EL)); words = collections.Counter()
    for e, nm, j, ms in EL:
        g = struct.unpack('>16I', m.read(e + 0xe0, 0x40)); words['%x' % g[10]] += 1
        if g[1]: TAB[e] = ([tuple(g[2 + k].to_bytes(4, 'big')) for k in range(8)], g[1], g[10], g[11])
    allowed = sorted([(e + 0xe4, e + 0x110) for e, *_ in EL] + [(WK, WK + 32)]); A0 = np.array([a for a, _ in allowed]); A1 = np.array([b for _, b in allowed]); out = []
    for a, o, n in ch:
        for q in range(len(n)):
            if o[q] != n[q]:
                i = np.searchsorted(A0, a + q, 'right') - 1
                if i < 0 or a + q >= A1[i]: out.append(('%x' % (a + q), o[q], n[q]))
    print('words at +108:', dict(words.most_common(9))); print('bytes written outside of the 44 bytes of the elements and the work memory:', len(out), out[:4])
    LV = {}; nb = {}; show = {}; B = collections.Counter()
    for e, nm, j, ms in EL:
        if e not in TAB: continue
        E, z, z2, c = TAB[e]; fl = S.u8(e + 0xbc); lc, lr = (S.u8(e + 0xc0), S.u8(e + 0xc1)) if fl & 0x80 else (0, 0); assert z == z2; rr = 0
        assert all(entry(z, k, 255) + (z >> 5 & 7) < 8 for k in range(1 << lc + lr)), hex(z)
        for mt in ms:
            im, = pictures(S, mt); off, f, wh = PIC[im]; w, h = wh >> 16, wh & 0xffff; five = f >> 8 & 255 == 0x88; key = (im, lc, lr, tuple(E)); cw, ch_ = w >> lc, h >> lr; rr = max(rr, max(cw, ch_) // min(cw, ch_))
            if len(ms) == 1: PT_[off, 1 << lc, 1 << lr] = (E, z)
            if key in nb: continue
            if im not in LV: LV[im] = levels(C, off, w, h, five, f >> 16 & 255)
            q = prove2(LV[im], lc, lr, E, z); nb[key] = len(q); B['pictures x tables'] += 1; B['with an offence'] += bool(q)
            for k, l, s, n, a, t, sz in q: B['offences: picture level %s' % ('0' if n == 0 else 'n')] += 1; B['shown at most ' + ('1/255' if a <= 1.0001 / 255 else '4/255' if a < 4.001 / 255 else '16/255' if a < 16.001 / 255 else 'more')] += 1; show.setdefault((S.cs(S.u32(im), 60), 1 << lc, 1 << lr), []).append((k, l, s, n, round(a * 255, 1), t, sz))
        q = (z & 0xffffff00) - (0x3ef5c300 if W2 == 'old' else 0x3ee14800); assert q == (rr.bit_length() - 1) << 23, (hex(z), rr)
        assert all(l + r_ <= 127 and t + b <= 127 for l, r_, t, b in E), E
    print('proof:', dict(B)); [print('   ', k, len(v), v[:5]) for k, v in sorted(show.items(), key=lambda x: -max(q[4] for q in x[1]))[:12]]
    pickle.dump((TAB, PT_), open(H + 'x/tab2_%s_%s.pkl' % (TAG, SN), 'wb')); print('second run: ', end=''); s0 = {e: m.read(e + 0xe0, 0x40) for e, *_ in EL}; r = m.call(sym['.trim_end'], 1); print('elements changed', sum(m.read(e + 0xe0, 0x40) != v for e, v in s0.items()), ', pictures read again', m.r32(WK + 16) - st[4], ', instructions', r.n)
    m.call(sym['.trim_check']); print('check: differences', m.r32(WK + 28))
