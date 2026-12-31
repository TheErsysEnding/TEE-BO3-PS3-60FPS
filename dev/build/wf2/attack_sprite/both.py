"""both.py [fire|r20c] [frame3|frame1] [part file]: both table makers of the combined file (sprite borders 42ff70, effect programs 24a86c) in one machine, machine code exactly as partlive.py lays it out.
Runs: only one, only the other, one after the other in both orders, and both a second time (a second batch of files).  Everything that is written must be the sum of the two single runs, whatever the order."""
import os; os.environ.setdefault('OPENBLAS_NUM_THREADS', '1'); os.environ.setdefault('BUILD', 'bo3zm19s')
import sys; A = sys.argv[1:]; PF = A[2] if len(A) > 2 else 'part.json'; sys.argv = ['x', 'new'] + A[:2]
from tabchk import *; import json
pl.O = H + 'x/obj/'; C0 = json.load(open(H + PF)); B, V, info = pl.make(C0); import subprocess
def syms(n): return {l.split()[2]: int(l.split()[0], 16) for l in pl.run(pl.BIN + 'nm.exe', pl.O + n + '.elf').splitlines() if len(l.split()) == 3}
s1, s2 = syms('trimtab'), syms('fxp'); TE, FE = s1['.trim_end'], s2['.fxp_end']; W1, W2 = int(info['trimtab']['work'], 16), int(info['fxp']['work'], 16); print('trim_end %x, fxp_end %x, work memory %x %x' % (TE, FE, W1, W2))
S = Snap(SN); S2 = Snap('r20'); C = Mem(REC); EL = list(elements(S)); PIC = {}
for e, nm, j, ms in EL:
    for m in ms:
        for im in pictures(S, m):
            if S.ok(im, 56): PIC[im] = record(S, im)
PG = set()
for off, f, wh in PIC.values():
    if (f & 255) == 0x29: n = sum(max(1, ((wh >> 16) >> l) + 3 >> 2) * max(1, ((wh & 0xffff) >> l) + 3 >> 2) * 16 for l in range(f >> 16 & 255)); PG |= set(range(0xc0000000 + off >> 12, (0xc0000000 + off + n + 4095) >> 12))
PG = {p for p in PG if C.b(p << 12, 4096) is not None}; STUB = 0xbe8680 + 0x5900
def mk():
    global AT, WK
    m = ppcrun.Machine(ppcrun.BASE, snap='@BO3@/logs/snap/' + SN); [m.write(a, b) for a, b in B]
    if SN == 'r20c': m.write(STUB, S2.rd(STUB, 0x90)); m.write(0xdc8400, S2.rd(0xdc8400, 32))
    pg = sorted(PG); i = 0
    while i < len(pg):
        j = i
        while j + 1 < len(pg) and pg[j + 1] == pg[j] + 1 and j - i < 255: j += 1
        a, n = pg[i] << 12, (j - i + 1) << 12; m.map(a, n); m.write(a, C.b(a, n)); i = j + 1
    m.keep(); return m
def state(m):
    D = {}
    for a, o, n in m.changed():
        for q in range(len(n)):
            if o[q] != n[q] and not 0xcffff000 <= a < 0xd0100000: D[a + q] = n[q]
    for w, k in ((W1, 6), (W2, 7)):                                        # ticks of the run: not the same every time
        for q in range(4): D.pop(w + 4 * k + q, None)
    return D
R = {}
for name, seq in (('trim', [TE]), ('fxp', [FE]), ('trim fxp', [TE, FE]), ('fxp trim', [FE, TE]), ('trim fxp trim fxp', [TE, FE, TE, FE])):
    m = mk(); r = [m.call(f, 0x1234) for f in seq]; assert not any(q.abi for q in r), [q.abi for q in r]; R[name] = state(m); w1, w2 = m.r32(W1, 8), m.r32(W2, 12); m.close(); print('%-18s %6d bytes changed | borders: runs %x elements %x with table %x pictures %x | programs: runs %x exchanged %x refused %x marks y %x z %x of %x w %x' % (name, len(R[name]), *w1[1:5], *w2[1:7], w2[8]))
sumd = dict(R['trim']); both_ = set(R['trim']) & set(R['fxp']); sumd.update(R['fxp']); cnt = {w + 4 * k + q for w in (W1, W2) for k in range(12) for q in range(4)}
print('bytes written by both parts:', len(both_)); f = lambda X: {k: v for k, v in X.items() if k not in cnt}
for n in ('trim fxp', 'fxp trim', 'trim fxp trim fxp'): print('%-18s the sum of the two single runs: %s' % (n, 'YES' if f(R[n]) == f(sumd) else 'NO, %d bytes' % len({k for k in set(f(R[n])) | set(f(sumd)) if f(R[n]).get(k) != f(sumd).get(k)})))
M = open(H + 'x/mem2_new_%s.bin' % SN, 'rb').read() if os.path.exists(H + 'x/mem2_new_%s.bin' % SN) else b''; bad = n = o = 0
while o < len(M):
    a, l = struct.unpack_from('>2I', M, o); q = M[o + 8:o + 8 + l]; o += 8 + l; n += 1; bad += any(R['fxp trim'].get(a + k, S.u8(a + k)) != q[k] for k in range(l))
print('tables the same as in the proved run of the part alone: %d elements, %d different' % (n, bad))
