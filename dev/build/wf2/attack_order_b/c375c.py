"""c375c.py: more forms: every order and every bracket of the four terms, each product fused or rounded before, cut (SPE) or to nearest (main processor)"""
import sys, itertools, io, contextlib; sys.path.insert(0, '@BO3@/build/wf2/attack_order_b')
with contextlib.redirect_stdout(io.StringIO()): import c375b
from c375b import D, np
from spu import tr, tzadd
rn = lambda v: np.float64(np.float32(v))
def ops(mode): return (lambda a, b: tr(tzadd(a, b)), lambda a, b: tr(a * b), lambda a, b, c: tr(tzadd(a * b, c))) if mode == 'cut' else (lambda a, b: rn(a + b), lambda a, b: rn(a * b), lambda a, b, c: rn(a * b + c))
hits = []
for mode in ('cut', 'near'):
    add, mul, ma = ops(mode)
    for p in itertools.permutations(range(4)):
        for fus in itertools.product((0, 1), repeat=4):
            def term(k, r, e): return ('p', e[k], r[k])                              # e[3] = 1
            def val(t): return mul(t[1], t[2]) if t[0] == 'p' else t[1]
            def plus(a, b, f):
                if f and b[0] == 'p': return ('v', ma(b[1], b[2], val(a)))
                if f and a[0] == 'p': return ('v', ma(a[1], a[2], val(b)))
                return ('v', add(val(a), val(b)))
            def chain(r, e): t = [term(k, r, e) for k in p]; return val(plus(plus(plus(t[0], t[1], fus[0]), t[2], fus[1]), t[3], fus[2]))
            def tree(r, e): t = [term(k, r, e) for k in p]; return val(plus(plus(t[0], t[1], fus[0]), plus(t[2], t[3], fus[1]), 0))
            for nm, fn in (('chain', chain), ('pairs', tree)):
                sc = []
                for name, r, e, vm, pm, S in D: sc.append(int((np.float64(fn(r, e)) == S[4.0][0][3]).sum()))
                hits.append((sum(sc), mode, nm, p, fus, sc))
hits.sort(key=lambda x: -x[0]); seen = set()
for h in hits[:14]: print(h)
