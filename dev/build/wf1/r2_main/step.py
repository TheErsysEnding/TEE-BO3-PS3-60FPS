"""step.py snap fn from to : memory that every step (call site) of a function reads (16 byte pieces, read before written) and changes; stored in steps_<snap>_<fn>.pkl
as module: load(snap, fn) -> [(site, target, R set of ea >> 4, W dict ea -> (old, new))] in the order of the run"""
import sys, pickle, struct, os; sys.path.insert(0, '@BO3@/build/wf1/r2_main')
D = '@BO3@/build/wf1/r2_main/'
def load(snap, fn): return pickle.load(open(D + 'steps_%s_%x.pkl' % (snap, fn), 'rb'))
def run(snap, fn, lo, hi, who='main'):
    from tst import mach, go
    m = mach(snap, who); m.option('cleanstack', 1); sites = []
    code = m.read(fn, hi - fn + 4)
    for a in range(lo, hi + 4, 4):
        w = struct.unpack('>I', code[a - fn:a - fn + 4])[0]
        if w >> 26 == 18: t = (w & 0x3fffffc) - ((w & 0x2000000) << 1) + a; (w & 1 or not fn <= t < hi + 0x100) and sites.append((a, t))
    S = []; cur = [None]
    def close(m):
        if cur[0] is not None:
            R = m.wasread(); W = m.changed(stack=True); S.append((cur[0][0], cur[0][1], R, W))
        m.keep(); m.option('track', 1)
    def h(site):
        def f(m): close(m); cur[0] = site; return 'original'
        return f
    first = [True]
    for s in sites: m.hook(s[0], py=h(s), log=False)
    def end(m): close(m); cur[0] = None; return 'original'
    m.hook(hi + 4, py=end, log=False)
    r = go(m, who, snap); print(snap, '%x' % fn, r.n, m.where(r)[:20], len(S), 'steps'); m.close()
    pickle.dump(S, open(D + 'steps_%s_%x.pkl' % (snap, fn), 'wb')); return S
if __name__ == '__main__':
    a = sys.argv; run(a[1], int(a[2], 16), int(a[3], 16), int(a[4], 16))
