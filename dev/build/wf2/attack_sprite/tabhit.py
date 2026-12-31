"""tabhit.py: do the exchanged effect programs (fx3 of fx, as fpx.py loaded them at 23:37) fall on an entry 2 = 'not worth it' of the shortener's table?  Only files of this PC."""
import os; os.environ.setdefault('OPENBLAS_NUM_THREADS', '1')
import sys, struct, io, contextlib, itertools; sys.argv = ['x']; os.environ['FPXDIR'] = '@BO3@/build/wf2/attack_sprite/x/'; sys.path[:0] = ['@BO3@/build/wf2/fpload', '@BO3@/src']
sys.path[:0] = ['@BO3@/build/wf2/fx/pd', '@BO3@/build/wf2/fx']; import fpdis, fx3gen, fpx, numpy as np; from snapmem import Snap
idx = lambda k: (k >> 7 ^ k >> 17) & 511
for sn in ('fire', 'r20c'):
    S = Snap(sn); rd = lambda A: [S.rd(a, n) for a, n in A]; U = fpx.parse({fpx.POOL: S.rd(fpx.POOL, 16 * fpx.NP), **{a: S.rd(a, n) for a, n in fpx.RECS}}); L = fpx.finish(rd, U); R = fpx.rooms(rd); T = S.rd(0x2c96100, 512); N = fpx.names(L)
    print(sn, 'table: unknown %d, worth it %d, not %d' % tuple(T.count(bytes([k])) for k in range(3)), '| free rooms', ' '.join('%x..%x' % r[:2] for r in R))
    E = [k for k in range(len(L)) if 'effect_simple' in N[k]]
    for k in E: a = L[k]['addr']; print('   %3d records  %-46s pool %x  address %x  index %3d  table %d' % (L[k]['n'], N[k][:46], fpx.POOL + 16 * L[k]['i'], a, idx(a), T[idx(a)]))
    for v in ('@BO3@/build/wf2/fx/pd/fx3bet.py@effect_simple',):
        with contextlib.redirect_stdout(io.StringIO()): n = fpx.version(L, v); J = fpx.make(L, [v], R)
        print('   new places in the order of this memory copy (%d bytes):' % sum(len(b) for _, b in J['data']))
        for row in J['rows']: i = next(k for k in range(len(L)) if fpx.POOL + 16 * L[k]['i'] + 4 == row[0]); a = row[2]; print('      %-46s %5d bytes at %x  index %3d  table %d' % (N[i][:46], len(n[i]), a, idx(a), T[idx(a)]))
        Q = {N[i][19:27]: len(n[i]) + 31 & ~15 for i in range(len(L)) if n[i]}; H = {k: [0, 0] for k in Q}          # all orders
        for p in itertools.permutations(Q):
            a = R[0][0] + 15 & ~15
            for k in p: H[k][T[idx(a)] == 2] += 1; a += Q[k]
        print('   share of all orders in which a program falls on a 2:', {k: round(v[1] / sum(v), 2) for k, v in H.items()})
