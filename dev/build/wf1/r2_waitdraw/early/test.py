"""test.py snap [until=ret|end] variants...: a picture with the original order and with part E, memory at the end compared.
variant late: jobs r_sceneents_* / r_model_skin only run when main waits for them (the order of all allocations is the same in both ways)
variant early: they run at once when they are issued = in front of all effect jobs; original run: as late"""
import sys, os; sys.path.insert(0, '@BO3@/build/wf1/r2_waitdraw/sim'); A = sys.argv[1:]
os.environ['BUILD'] = 'bo3zmt35s'; WT = [int(x, 16) for x in os.environ.get('WATCH', '').split(',') if x]
if WT: sys.path.insert(0, '@BO3@/build/wf1/r2_waitdraw/sim/pw'); import ppcrun; assert 'pw' in ppcrun.__file__; sys.path.insert(0, '@BO3@/src/ppc')
from sim import *
if WT: assert 'pw' in sys.modules['ppcrun'].__file__
def part():
    keep = sys.argv; out = sys.stdout; import importlib; sys.path.insert(0, '@BO3@/src'); sys.argv = ['x', D + 'early/live.json']; import partlive; sys.argv = keep
    B, V, info = partlive.make(json.load(open(D + 'early/live.json'))); return B, V
SCENE = ('r_sceneents_dobj', 'r_sceneents_model', 'r_sceneents_dynent', 'r_sceneents_brush', 'r_sceneents_glassbrush', 'r_sceneents_dynbrush', 'r_model_skin')
def go(sn, sw, early, until, B, V, prep=None, fill=0x5a):
    S = Sim(sn, T35, order='lazy', skip=[]); m = S.m; st = {}
    for a, b in B: m.write(a, b)
    for a, w in V['1']: m.w32(a, w)
    m.w32(0x2c9eac0, sw)
    if prep: prep(S)
    def dirt(m): sp = m.regs.r[1] & 0xffffffff; m.write(sp - 0x3000, bytes([fill]) * 0x3000)                      # what lies below the stack pointer is the same in all runs
    def before(m):                                                                                          # both runs: figures and skeletons are finished before the effects that are cut by portals (part E waits for them itself)
        if 'w' not in st:
            st['w'] = 1; keep = m.regs.copy()
            for x in (0xe0ceb0, 0xe0d030, 0xe0d000, 0xe0d060): m.call(0x61e640, x)
            m.regs = keep
        dirt(m); return 'original'
    m.hook(0x41e8cc, py=before)
    for x in (0x41e9b4, 0x41e9dc, 0x41e9f0): m.hook(x, py=lambda m: (dirt(m), 'original')[1])
    def wait(m):
        c = (m.regs.r[3] & 0xffffffff) or S.m.r32(G) + 0x58; t = m.regs.r[4]; idle = 0
        while S.pair(c) > t:
            L = [j for j in S.jobs if S.can(j)]; own = [j for j in L if c - 0x18 == j.mod or c == j.grp]; F = [j for j in L if S.name(j) not in SCENE]; j = (own or F or L)[0]
            if idle > len(own): j = (F or L)[idle % len(F or L)]
            S.jobs.remove(j); ok = S.run(j); idle = 0 if ok else idle + 1; assert idle < 400, (hex(c), len(L), len(own))
        return 0
    m.hook(0x192ec, py=wait); order = []
    if early:
        real = S.push; rw = S.wake
        def now():
            while S.depth < 3:
                j = next((j for j in S.jobs if S.name(j) in SCENE and S.can(j) and j.tries < 1), None)
                if j is None: return
                S.jobs.remove(j); S.run(j)
        def push(m): r = real(m); now(); return r
        def wake(m): r = rw(m); now(); return r
        S.push = push; S.wake = wake; m.hook(0x9653f4, py=push); m.hook(0x19158, py=wake)
        a = json.load(open(T35[:-4] + '.parts.json'))['parts']['leaf_sys_jobadd']['sym']['ja_378']; a = int(a, 16); w = m.r32(a, 0x100)
        for x in [a + 4 * i for i in range(0x100) if w[i] == 0x70600102 and w[i - 1] == 0x80660034]: m.hook(x, py=lambda m: (wake(m), 'original')[1])
    run0 = S.run
    def run(j):
        order.append(S.name(j))
        if not struct.unpack_from('>I', j.b, 0x78)[0]: dirt(m)
        return run0(j)
    S.run = run
    class Stop(Exception): pass
    if until == 'ret': m.hook(0x41f440, py=lambda m: (_ for _ in ()).throw(Stop()))
    m.keep(); S.clock()
    if WT:
        for x in WT: m.option('watch', x)
        m.option('track', 1); real = S.run; num = [0]
        def run(j): num[0] += 1; k = num[0]; m.option('mark', k); names[k] = S.name(j); ok = real(j); num[0] += 1; m.option('mark', num[0]); names[num[0]] = 'after ' + S.name(j); return ok
        names = {0: 'start'}; S.run = run; S.names = names
    try: r = m.call(0x1e4de4, check=False); end = r.stop + (' ' + r.msg + ' ' + m.where(r)[:300] if r.stop != 'ret' else '')
    except Stop: end = 'after 41d668'
    # what is left over runs in the order of the queue
    n = 0
    while until != 'ret' and S.jobs and n < 5000:
        j = next((j for j in S.jobs if S.can(j)), None); n += 1
        if j is None: break
        S.jobs.remove(j); S.run(j)
    ch = m.changed(); o = {}
    for q, old, new in ch: o[q] = (old, new)
    return S, o, order, end
def compare(S1, a, S2, b, show=60):
    m1, m2 = S1.m, S2.m; R = []
    for q in list(a) + list(b):
        n = len((a.get(q) or b.get(q))[1]); R.append((q, q + n))
    R.sort(); J = []
    for x, y in R:
        if J and x <= J[-1][1]: J[-1][1] = max(J[-1][1], y)
        else: J.append([x, y])
    D_ = []
    for x, y in J:
        p, q = m1.read(x, y - x), m2.read(x, y - x)
        if p != q:
            for i in range(0, y - x):
                if p[i] != q[i]:
                    if D_ and x + i - D_[-1][1] < 16: D_[-1][1] = x + i + 1
                    else: D_.append([x + i, x + i + 1])
    return D_, sum(y - x for x, y in J)
SKIP = ((0xe46400, 0xe46a00, 'queues'), (0x41000000, 0x41140000, 'simulator'), (0x38f38000, 0x38f80000, 'job items'), (0xd0030000, 0xd0060000, 'stack'), (0x2c9eac0, 0x2c9eb00, 'own words'), (0xe0b938, 0xe0b93c, 'issues of r_sceneents_model'))
def why(a):
    for x, y, n in SKIP:
        if x <= a < y: return n
def watched(S, t):
    n = 0; o = collections.OrderedDict()
    for l in open(D + 'sim/out/watch.txt'):
        if l[0] == '-': n = int(l[3:]); continue
        w = l.split(); k = (n, S.names.get(n, '?'), w[0], w[1], w[2], w[4], w[6]); o[k] = o.get(k, 0) + 1
    print('-- accesses in', t)
    for k, v in o.items(): print('   %4d %-26s %s %s %s bytes pc %s lr %s  *%d' % (k + (v,)))
def inside(L, x, y): return any(a <= x and y <= b for a, b in L)
if __name__ == '__main__' and WT:
    sn = A[0]; until = A[1]; B, V = part()
    for sw, e in ((0, False), (1, 'early' in A[2:])):
        S1, a, o1, e1 = go(sn, sw, e, until, B, V); S1.m.close(); watched(S1, 'part E' if sw else 'original')
    raise SystemExit
if __name__ == '__main__':
    sn = A[0]; until = A[1]; B, V = part()
    S1, a, o1, e1 = go(sn, 0, False, until, B, V); S0, a0, o0, e0 = go(sn, 0, False, until, B, V, fill=0xc3); g, _ = compare(S1, a, S0, a0); G0 = [(x & ~3, y + 3 & ~3) for x, y in g if not why(x)]
    print('original twice with another dirt below the stack pointer: %d ranges, %d bytes differ' % (len(G0), sum(y - x for x, y in G0))); S0.m.close()
    for v in A[2:]:
        S2, b, o2, e2 = go(sn, 1, v == 'early', until, B, V)
        print('==', sn, v, 'ends', e1, e2, 'jobs', len(o1), len(o2), 'left', len(S1.jobs), len(S2.jobs), 'work', ' '.join('%x' % x for x in S2.m.r32(0x2c9eac0, 7)))
        c1, c2 = collections.Counter(o1), collections.Counter(o2); print('   jobs that differ in number:', {k: (c1[k], c2[k]) for k in set(c1) | set(c2) if c1[k] != c2[k]})
        k = next((i for i, (x, y) in enumerate(zip(o1, o2)) if x != y), None); print('   first difference in the order of the jobs:', k, o1[k:k + 3] if k is not None else '', o2[k:k + 3] if k is not None else '')
        d, tot = compare(S1, a, S2, b); C = collections.Counter(); rest = []
        for x, y in d:
            w = why(x)
            if w: C[w] += 1
            elif inside(G0, x, y): C['dirt of the stack'] += 1
            else: rest.append((x, y))
        print('   bytes compared %d, ranges that differ %d: explained %s, LEFT %d' % (tot, len(d), dict(C), len(rest)))
        for x, y in rest[:int(os.environ.get('SHOW', 60))]: print('     %8x..%8x %5d  %s | %s' % (x, y, y - x, S1.m.read(x & ~3, 16).hex(' ', 4), S2.m.read(x & ~3, 16).hex(' ', 4)))
        S2.m.close()
    S1.m.close()
