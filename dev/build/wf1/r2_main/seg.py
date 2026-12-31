"""seg.py snap out name=addr [name=addr ...] : reads (16 byte pieces) and changes of the main thread between any marks of a whole picture; stored in seg_<out>_<snap>.pkl as [(name, R, W)]
as module: S = load(out, snap); conf(S, 'a', 'b') prints what a writes and b reads, a reads and b writes, both write"""
import sys, pickle; sys.path.insert(0, '@BO3@/build/wf1/r2_main'); D = '@BO3@/build/wf1/r2_main/'
from dep import rset, wset, show
def run(snap, out, marks, who='main', prep=None):
    from tst import mach, go
    m = mach(snap, who); m.option('cleanstack', 1); S = []; cur = [None]
    if prep: prep(m)
    def close(m):
        if cur[0] is not None: S.append((cur[0], m.wasread(), m.changed(stack=True), m.regs.r[1] & 0xffffffff))
        m.keep(); m.option('track', 1)
    def h(n):
        def f(m): close(m); cur[0] = n; return 'original'
        return f
    for n, a in marks: m.hook(a, py=h(n), args=0, log=False)
    m.keep(); m.option('track', 1); cur[0] = 'start'; r = go(m, who, snap); close(m); print(snap, r.n, m.where(r)[:20], [(x[0], len(rset(x[1])), len(wset(x[2]))) for x in S]); m.close()
    pickle.dump(S, open(D + 'seg_%s_%s.pkl' % (out, snap), 'wb')); return S
def load(out, snap): return pickle.load(open(D + 'seg_%s_%s.pkl' % (out, snap), 'rb'))
def sets(S, name):
    R, W = set(), set()
    for x in S:
        if x[0] == name: R |= rset(x[1]); W |= wset(x[2])
    return R, W
def conf(S, a, b, stack=0xd0000000):
    """a = list of names that come first today, b = list of names that shall come before them"""
    RA, WA, RB, WB = set(), set(), set(), set()
    for n in a: r, w = sets(S, n); RA |= r; WA |= w
    for n in b: r, w = sets(S, n); RB |= r; WB |= w
    lo = lambda s, sh=0: {x for x in s if not 0xd0000000 >> sh <= x < 0xd1000000 >> sh}
    print('  %s writes and %s reads: %s' % (a, b, show({x for x in lo(WA) if x >> 4 in RB}, 40))); print('  %s reads and %s writes: %s' % (a, b, show({x for x in lo(WB) if x >> 4 in RA}, 40))); print('  both write: %s' % show(lo(WA & WB), 40))
if __name__ == '__main__':
    run(sys.argv[1], sys.argv[2], [(x.split('=')[0], int(x.split('=')[1], 16)) for x in sys.argv[3:]])
