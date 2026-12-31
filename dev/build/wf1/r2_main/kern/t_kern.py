"""functions outside of the scene with and without kern.S: memory at the end, calls to the system"""
import sys, collections; sys.path.insert(0, '@BO3@/build/wf1/r2_main'); from tst import *
CFG = sys.argv[1] if len(sys.argv) > 1 else '@BO3@/build/wf1/r2_main/kern/live.json'
B, V = build(CFG); B1, W1 = B, V['1']
def imports(m, C):
    def mkh(n):
        def h(m): C[n] += 1; return 'original'
        return h
    for n, h in m._imp.items(): m.hook(h - 16, py=mkh(n), args=0, log=False)
def pair(snap, calls, words=W1, reps=1, prep=None, show=True, tbstep=None):
    R = []
    for k in (0, 1):
        m = mach(snap, 'main', B1 if k else (), words if k else ()); C = collections.Counter(); imports(m, C); SC = collections.Counter()
        for nr in (43, 141, 85, 86, 87, 90, 92, 93, 94, 102, 104, 107, 108, 114, 130, 131, 133, 138):
            def f(nr=nr):
                def g(m): SC[nr] += 1; return 0
                return g
            m.syscall(nr, py=f(), args=0, log=False)
        def t145(m):
            SC[145] += 1; r = m.regs.r; m.w64(r[3] & 0xffffffff, 1700000000) if hasattr(m, 'w64') else (m.w32(r[3] & 0xffffffff, 0), m.w32((r[3] & 0xffffffff) + 4, 1700000000)); m.w32(r[4] & 0xffffffff, 0); m.w32((r[4] & 0xffffffff) + 4, 5000); return 0
        m.syscall(145, py=t145, args=0, log=False)
        if tbstep is not None: m.option('tbstep', tbstep)
        if prep: prep(m)
        m.option('cleanstack', 1); m.keep(); N = []
        for i in range(reps):
            for c in calls:
                f, a = c[0], c[1:]; fl = [x for x in a if isinstance(x, float)]; r = m.call(f, *[x for x in a if not isinstance(x, float)], f=tuple(fl), check=False, limit=10 ** 7); N.append((r.n, m.where(r)[:12]))
        R.append((m, N, C, SC))
    a, b = R[0][0], R[1][0]; d = diff(a, b); bad = {n: (R[0][2][n], R[1][2][n]) for n in set(R[0][2]) | set(R[1][2]) if R[0][2][n] != R[1][2][n]}; bs = {n: (R[0][3][n], R[1][3][n]) for n in set(R[0][3]) | set(R[1][3]) if R[0][3][n] != R[1][3][n]}
    if show: print('%s %s x%d: %s -> %s, %d words different %s\n     imports %s syscalls %s' % (snap, ['%x' % c[0] for c in calls], reps, [n for n in R[0][1]][:6], [n for n in R[1][1]][:6], len(d), ['%x..%x (%d) %08x %08x' % (q[0], q[1] + 4, q[2], a.r32(q[0]), b.r32(q[0])) for q in groups(d)][:30], bad, bs), flush=True)
    a.close(); b.close(); return d
if __name__ == '__main__':
    for snap in ('r20c', 'fire'):
        pair(snap, [(0x1d71a0, 0, 17, 17.0)]); pair(snap, [(0x1e2ef4,)], reps=3); pair(snap, [(0xd35a8, 0)], reps=3); pair(snap, [(0x4c64fc, 0, 17)], reps=2); pair(snap, [(0x50c038,)], reps=2); pair(snap, [(0x1c5940, 0)], reps=1)
