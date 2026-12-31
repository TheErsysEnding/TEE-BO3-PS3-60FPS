"""tpic.py snap part,part.. [server|main|both|cross] [cost] [nostat]: whole server frame / whole picture / crosshair ray with zm_t35s.elf against the same with my parts on top, cold tables and then warm tables (work memory of all own parts kept from the first run): memory at the end must be the same (without the work memory of the parts)"""
import os
import sys, time; sys.path.insert(0, '@BO3@/build/wf1/r2_rays'); import mk; A = sys.argv[1:]; from rig import *; import struct
AT, WORK = (0xd44000, 0x2c9e200) if 't36s' in os.environ.get('NEWELF', '') else (0xd3ed00, 0x2c9b900); WLO, WHI = 0x2c96540, 0x2ca0000
CD = {'fig': ['-DWAITB=0u', '-DWAITF=0u']}                 # the clock of the interpreter stands still: no waiting between two builds
def load_parts(m, names, at=AT, work=WORK, stat=1, on=True, regen=True):
    """code, tables and words of the parts into the machine -> (words [(address, old, new)], symbols, work areas)"""
    W = []; S = {}; K = []
    for n in names:
        d = {}
        if n in mk.WK: d['WORK'] = work
        if stat: d['STAT'] = 1
        if n == 'walk': d.update({x.split('=')[0]: int(x.split('=')[1]) for x in os.environ.get('WALKDEF', '').split()})
        if n == 'map': d.update({x.split('=')[0]: int(x.split('=')[1]) for x in os.environ.get('MAPDEF', '').split()})    # build switches of the part map
        b, y = mk.build(n, at, CD.get(n, ()), regen=regen, **d); m.write(at, b); S.update({n + ':' + k.lstrip('.'): v for k, v in y.items() if at <= v < at + len(b) and not k.startswith('.L')})
        for a, w in mk.places(n, y): assert m.r32(a) == mk.old(a), '%x' % a; W.append((a, mk.old(a), w))
        at = at + len(b) + 63 & ~63
        if n in mk.WK: m.write(work, bytes(mk.WK[n])); K.append((n, work, mk.WK[n])); work = work + mk.WK[n] + 127 & ~127
    if on:
        for a, o, w in W: m.w32(a, w)
    m.keep(); return W, S, K
def mem(m, lo=WLO, hi=WHI): return {a + i: b[i] for a, o, b in m.changed() for i in range(len(b)) if not lo <= a + i < hi}
def ranges(d):
    g = []
    for x in d:
        if g and x - g[-1][1] <= 8: g[-1][1] = x
        else: g.append([x, x])
    return ['%x+%x' % (u, v - u + 1) for u, v in g]
def go(m, w): return m.call(0xd5d68, 0, check=False) if w == 'cross' else run(m, w)
def cyc(m, w, model='game'):
    m.costs(model); m.option('mode', 2); m.option('coldcache'); r = go(m, w); p = m.profile(); m.option('mode', 0); m.clearprofile(); m.reset(); return r.cyc, p
if __name__ == '__main__':
    snap, parts = A[0], A[1].split(','); who = A[2] if len(A) > 2 else 'both'; COST = 'cost' in A
    for w in (('server', 'main') if who == 'both' else ('main', 'server', 'cross') if who == 'all' else (who,)):
        m = rig(snap, 'main' if w == 'cross' else w); m.option('cleanstack', 1); m.keep(); R = []
        for new in (0, 1):
            if new: W, S, K = load_parts(m, parts, stat='nostat' not in A)
            for warm in (0, 1):
                if warm: m.write(WLO, wk); m.keep()
                t = time.time(); r = go(m, w); M = mem(m); wk = m.read(WLO, WHI - WLO); st = (lambda x: m.read(x, 1)[0]); R.append((r.n, m.where(r)[:60], M, wk)); m.reset()
                if new:
                    O = R[warm]; d = sorted(x for x in set(M) | set(O[2]) if M.get(x) != O[2].get(x)); d = [x for x in d if M.get(x, st(x)) != O[2].get(x, st(x))]
                    print('%s %s %s: old %d new %d instructions (%+d), %s / %s, %d bytes changed, %d DIFFERENT %s' % (snap, w, 'warm' if warm else 'cold', O[0], r.n, r.n - O[0], O[1][:12], R[-1][1][:12], len(M), len(d), ranges(d)[:12]))
                    for n, a, k in K: print('   %s counters' % n, struct.unpack('>8I', wk[a - WLO:a - WLO + 32]), 'c', struct.unpack('>12I', wk[a - WLO + 32:a - WLO + 80]))
                if warm and COST:
                    for model in ('game', 'alone'): c, p = cyc(m, w, model); R[-1] += (c,); print('   cycles %s, model %s: %d = %.3f ms' % ('new' if new else 'old', model, c, c / 3192e3), end='\n' if not new else '  saved %.3f ms\n' % ((R[1][4 + (model == 'alone')] - c) / 3192e3))
        m.close()
