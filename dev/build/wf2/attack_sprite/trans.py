"""trans.py: change over between the forms in the running game: tables of the author's first / second form or of my first form are there, then trim_end of the other one: must give exactly the tables of a clean start, and back"""
import os; os.environ.setdefault('OPENBLAS_NUM_THREADS', '1'); os.environ.setdefault('BUILD', 'bo3zm19s')
import sys; sys.argv = ['x', 'new', 'fire']
from tabchk import *
S = Snap('fire'); C = Mem('frame3'); EL = [e for e, *_ in elements(S)]; PIC = {}
for e, nm, j, ms in elements(S):
    for mt in ms:
        for im in pictures(S, mt):
            if S.ok(im, 56): PIC[im] = record(S, im)
PG = set()
for off, f, wh in PIC.values():
    if (f & 255) == 0x29: n = sum(max(1, ((wh >> 16) >> l) + 3 >> 2) * max(1, ((wh & 0xffff) >> l) + 3 >> 2) * 16 for l in range(f >> 16 & 255)); PG |= set(range(0xc0000000 + off >> 12, (0xc0000000 + off + n + 4095) >> 12))
PG = {p for p in PG if C.b(p << 12, 4096) is not None}; F = {'author 1': 'orig', 'mine 1': 't', 'author 2': 'orig2', 'mine 2': 't2'}; Q = {}
for i, (k, d) in enumerate(F.items()): Q[k] = pl.build('tr%d' % i, ['build/wf2/attack_sprite/%s/trimtab.c' % d], {'TRIMW': WK + 64 * i}, 0xd90000 + 0x4000 * i)
m = machine(S, C, b'\0\0\0\0', PG)
for i, (k, (code, sym)) in enumerate(Q.items()): m.write(0xd90000 + 0x4000 * i, code + bytes(-len(code) % 4)); m.write(WK + 64 * i, bytes(32))
m.keep(); T = lambda: {e: m.read(e + 0xe4, 0x2c) for e in EL}; clean = {}
for k, (c, s) in Q.items(): m.back() if hasattr(m, 'back') else None; [m.write(e + 0xe4, bytes(0x2c)) for e in EL]; m.call(s['.trim_end'], 0); clean[k] = T()
print({k: sum(any(v) for v in t.values()) for k, t in clean.items()})
for a in F:
    for b in ('mine 1', 'mine 2', 'author 2'):
        if a == b: continue
        [m.write(e + 0xe4, clean[a][e]) for e in EL]; m.call(Q[a][1]['.trim_set'], 0); m.write(WK + 64 * list(F).index(b), bytes(32)); m.call(Q[b][1]['.trim_end'], 0); x = T(); d = [e for e in EL if x[e] != clean[b][e]]; m.call(Q[b][1]['.trim_set'], 0); m.call(Q[b][1]['.trim_set'], 1); y = T(); u = [e for e in EL if y[e][:4] != clean[b][e][:4]]
        print('%s -> %s: elements that differ from a clean start %d; words for the job that differ after off / on %d %s' % (a, b, len(d), len(u), [(x[u[0]][:4].hex(), y[u[0]][:4].hex())] if u else ''))
