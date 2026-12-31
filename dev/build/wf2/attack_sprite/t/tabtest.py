"""tabtest.py [fire|r20c] [frame3|frame1]: runs trimtab.c (its machine code, in the PPE interpreter) over a memory copy of the running game + the chip's memory of a recording and compares every table with the reference (boxes.py, trim3.entries).
Also: nothing else is written, a second run changes nothing, off / on / check, another picture under the same material, bytes in use by somebody else, a material that must not take part."""
import sys, os, struct, time; A = sys.argv[1:]; sys.argv = ['x', A[0] if A else 'fire']; os.environ.setdefault('BUILD', 'bo3zm19s'); REC = A[1] if len(A) > 1 else 'frame3'
sys.path[:0] = ['@BO3@/src/ppc', '@BO3@/src', '@BO3@/build/wf2/mem']
import numpy as np, ppcrun, partlive as pl
from elem3 import *
from boxes import table
from frame import Mem
D = '@BO3@/build/wf2/mem/trim/'; pl.O = D + 'part/'; AT, WK = 0xd2f000, 0x2c9e100; b, sym = pl.build('trimtab', ['build/wf2/mem/trim/trimtab.c'], {'TRIMW': WK}, AT); print(len(b), 'bytes of code'); C = Mem(REC)
def entries(T, n):
    sh = max(0, n.bit_length() - 1 - 3); E = [[255] * 4 for _ in range(8)]
    for k, t in enumerate(T):
        if t is None: continue
        for j in range(k >> sh, 8, n >> sh): E[j] = [min(x, y) for x, y in zip(E[j], t)]
    return E, sh
# reference
WANT = {}; TB = {}; PIC = {}; why = collections.Counter(); MS = {}
for x, k, e, ty, ms in el:
    q = bytes(S.rd(e + 0xc0, 8)); lc, lr = q[0], q[1]; ok = lc + lr <= 6 and len(ms) <= 32; E = [[255] * 4 for _ in range(8)]; rr = 0; ims = []
    for m in ms:
        if not ok: break
        if m not in MS:
            P = programs(m); im = [i for h, i in imgs(m) if h == 0xa0ab1041]; g = bool(P) and all(p[1].startswith('effect_simple.hlsl#') for p in P) and all(p[2] & 0x7ff in (0x165, 0x125) and p[2] >> 16 & 0x7ff == p[2] & 0x7ff and p[2] & 0x1800 == 0x800 and not p[3] & 1 for p in P) and len(im) == 1
            if g: w8, wh = S.u32(im[0] + 8), S.u32(im[0] + 16); w, h = wh >> 16, wh & 0xffff; g = w8 & 0xff == 0x29 and w8 >> 8 & 0xff in (0x86, 0x88) and all(v & v - 1 == 0 and 8 <= v <= 2048 for v in (w, h))
            MS[m] = (im[0], w, h, w8 >> 8 & 0xff == 0x88, w8 >> 16 & 0xff, S.u32(im[0] + 4)) if g else None
        z = MS[m]
        if z is None or z[1] >> lc < 8 or z[2] >> lr < 8: ok = False; break
        im, w, h, five, mips, off = z; ims.append(im); PIC[im] = (off, (S.u32(im + 24) & 0xfffff) * 4)
        if (im, lc, lr) not in TB: TB[im, lc, lr] = entries(table(C, off, w, h, five, mips, 1 << lc, 1 << lr), 1 << lc + lr)
        E = [[min(p, q_) for p, q_ in zip(u, v)] for u, v in zip(E, TB[im, lc, lr][0])]; cw, ch = w >> lc, h >> lr; rr = max(rr, (max(cw, ch) // min(cw, ch)).bit_length() - 1)
    if not ok: WANT[e] = None; why['does not take part'] += 1; continue
    E = [[0 if v == 255 else v for v in u] for u in E]; a = any(any(u) for u in E); WANT[e] = ((0x3ef5c288 + (rr << 23) + max(0, lc + lr - 3)) if a else 1, bytes(sum(E, []))); why['with a table' if a else 'nothing to cut'] += 1
print('reference:', dict(why), len(TB), 'pictures x grids')
def machine():
    m = ppcrun.Machine(ppcrun.BASE, snap='@BO3@/logs/snap/' + sys.argv[1]); m.write(AT, b + bytes(-len(b) % 4)); m.write(WK, bytes(32)); pages = set()
    for off, n in PIC.values(): pages |= set(range(0xc0000000 + off >> 12, (0xc0000000 + off + n + 4095) >> 12))
    pg = sorted(pages); i = 0
    while i < len(pg):
        j = i
        while j + 1 < len(pg) and pg[j + 1] == pg[j] + 1: j += 1
        a, n = pg[i] << 12, (j - i + 1) << 12; m.map(a, n); m.write(a, C.b(a, n)); i = j + 1
    m.keep(); return m
m = machine(); t0 = time.time(); r = m.call(sym['.trim_end'], 0x1234); assert not r.abi, r.abi; assert r.r3 == 0x1234
def state(): return [m.r32(WK, 8)]
st = m.r32(WK, 8); print('run: %d instructions, %.1f s; counters: runs %d sprite elements %d with table %d pictures %d blocks read %d' % (r.n, time.time() - t0, *st[1:6]))
def compare(want, tx):
    bad = 0; n = 0
    for e, w in want.items():
        g = m.read(e + 0xe0, 0x40); h, = struct.unpack_from('>I', g, 4); h2, = struct.unpack_from('>I', g, 0x28)
        if w is None: ok = g[4:] == bytes(60)
        else: ok = h2 == w[0] and h == (w[0] if w[0] > 1 else 0) and g[8:40] == w[1] and g[0x30:] == bytes(16); n += 1
        if not ok:
            bad += 1
            if bad < 4: print('   element %x wrong: %s want %s' % (e, g[4:].hex(), w and ('%x' % w[0], w[1].hex())))
    print(tx, n, 'elements, wrong:', bad); return bad
bad = compare(WANT, 'against the reference:'); al = [(e + 0xe4, e + 0x110) for e in WANT] + [(WK, WK + 32)]; al.sort(); lo = np.array([a for a, _ in al]); hi = np.array([z for _, z in al])
def outside(): 
    ch = m.changed(); bad = []
    for a, o, n in ch:
        i = np.searchsorted(lo, a, 'right') - 1
        if i < 0 or a + len(n) > hi[i]: bad.append(hex(a))
    return len(ch), bad[:5]
print('written: places', outside()); used = {m.r32(e + 0x108) for e in WANT}; print('words for +e4:', ' '.join('%08x' % u for u in sorted(used)))
s0 = {e: m.read(e + 0xe0, 0x40) for e in WANT}; same = lambda: sum(m.read(e + 0xe0, 0x40) != v for e, v in s0.items())
r = m.call(sym['.trim_end'], 1); print('second run: elements changed', same(), 'pictures read again', m.r32(WK + 16) - st[4], 'instructions', r.n)
m.call(sym['.trim_check']); print('check: differences', m.r32(WK + 28), 'elements changed', same())
m.call(sym['.trim_set'], 0); print('off: +e4 not 0 in', sum(m.r32(e + 0xe4) != 0 for e in WANT), 'elements'); m.call(sym['.trim_end'], 1); print('  run while off: +e4 not 0 in', sum(m.r32(e + 0xe4) != 0 for e in WANT)); m.call(sym['.trim_set'], 1); print('on again: elements changed', same())
# one texel more in a picture: check finds it; another place of the picture in the record: worked out again
im = max(PIC, key=lambda i: sum(1 for x, k, e, ty, ms in el if WANT[e] and len(ms) == 1 and MS[ms[0]][0] == i)); off, n = PIC[im]; m.poke(0xc0000000 + off, b'\xff\x00' + bytes(6)); m.call(sym['.trim_check']); print('picture %s changed: check finds' % S.cs(S.u32(im)), m.r32(WK + 28), 'elements; elements that use it', sum(1 for x, k, e, ty, ms in el if WANT[e] and any(MS[q][0] == im for q in ms)))
m.w32(im + 8, S.u32(im + 8) ^ 0x10000); m.call(sym['.trim_end'], 1); print('record of the picture changed: elements worked out again', sum(m.read(e + 0x10c, 4) != s0[e][0x2c:0x30] for e in WANT))
# bytes in use, bad material
m = machine(); L = [e for e in WANT if WANT[e] and WANT[e][0] > 1]; e1, e2 = L[5], L[50]; m.w32(e1 + 0x100, 7); mm = next(ms[0] for x, k, e, ty, ms in el if e == e2); sw = S.u32(mm + 36); en = bytes(S.rd(S.u32(mm + 16), 37)); k0 = [v for v in en if v != 255][0]; m.w32(sw + 8 * k0 + 4, S.u32(sw + 8 * k0 + 4) | 1); m.keep(); m.call(sym['.trim_end'], 1); print('bytes in use: element left alone', m.read(e1 + 0xe4, 28) == bytes(28), '; material that writes depth: no table', m.read(e2 + 0xe4, 0x30) == bytes(0x30))
if 'cost' in A:
    m = machine(); m.option('mode', 2); r = m.call(sym['.trim_end'], 1); print('cost without the chip memory: %.0f cycles = %.1f ms' % (r.cyc, r.cyc / 3.2e6))
