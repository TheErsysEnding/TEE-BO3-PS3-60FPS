"""tst.py config.json [snap=r20c,fire] [who=main,server] [set=1] [clean=1] [sleep=2]: whole pictures of zm_t35s.elf against the same program with the parts of a config (partlive format): memory at the end, instructions.
as module: B, V = build(cfg); m = mach(snap, who, B, V['1']); run(m, who)"""
import sys, os, json, io, contextlib, collections, struct, time
A = [x for x in sys.argv[1:] if '=' not in x]; O = dict(x.split('=', 1) for x in sys.argv[1:] if '=' in x); os.environ.setdefault('PPCDEV', '@BO3@/src/ppc')
sys.path[:0] = ['@BO3@/src', '@BO3@/build/wf1/replay', '@BO3@/build/wf1/r2_main']
import base
from base import mk, go, ELF
def build(cfg):
    b0 = os.environ.get('BUILD'); os.environ['BUILD'] = 'patch/' + os.environ.get('TB', 'zm_t35s'); sa = sys.argv; sys.argv = ['x', os.path.abspath(cfg)]
    sys.modules.pop('partlive', None); import partlive as PL; sys.argv = sa; base.cached(PL)
    B, V, info = PL.make(json.load(open(cfg)))
    sys.modules.pop('partlive', None)
    if b0 is not None: os.environ['BUILD'] = b0
    else: os.environ.pop('BUILD')
    return B, V
def mach(snap, who, B=(), words=(), dt=None):
    m = mk(snap, who)
    for a, b in B: m.write(a, b)
    for a, w in words: m.w32(a, w)
    return m
def mem(m, lo=0x2c9b600, hi=0x2ca0000): return {a + i: b[i] for a, o, b in m.changed() for i in range(len(b)) if not lo <= a + i < hi}
def diff(a, b, skip=()):
    M, N = mem(a), mem(b); d = sorted({x & ~3 for x in set(M) | set(N) if (M[x] if x in M else a.read(x, 1)[0]) != (N[x] if x in N else b.read(x, 1)[0])}); return [x for x in d if not any(lo <= x < hi for lo, hi in skip)]
def groups(d, gap=64):
    g = []
    for x in d:
        if g and x - g[-1][1] <= gap: g[-1][1] = x; g[-1][2] += 1
        else: g.append([x, x, 1])
    return g
if __name__ == '__main__':
    B, V = build(A[0]); clean = O.get('clean', '1') == '1'; bad = 0
    for snap in O.get('snap', 'r20c,fire').split(','):
        for who in O.get('who', 'main,server').split(','):
            a = mach(snap, who); code = [(x, x + len(b)) for x, b in B if x < 0xdd0000]
            if clean: a.option('cleanstack', 1)
            a.keep(); ra = go(a, who, snap); sa = [x[0] for x in a.seen2]
            for k in O.get('set', '1').split(','):
                b = mach(snap, who, B, V[k])
                if clean: b.option('cleanstack', 1)
                b.keep(); rb = go(b, who, snap); d = diff(a, b); sb = [x[0] for x in b.seen2]
                print('%s %s set %s: %d -> %d instructions (%+.2f %%), end %s / %s, %d words different %s; system calls %d / %d %s' % (snap, who, k, ra.n, rb.n, 100 * (rb.n / ra.n - 1), a.where(ra)[:8], b.where(rb)[:8], len(d), ['%x..%x (%d) %08x %08x' % (q[0], q[1] + 4, q[2], a.r32(q[0]), b.r32(q[0])) for q in groups(d)][:40], len(sa), len(sb), {n: (sa.count(n), sb.count(n)) for n in set(sa) | set(sb) if sa.count(n) != sb.count(n)}), flush=True); bad += bool(d); b.close()
            a.close()
    sys.exit(bad > 0)
