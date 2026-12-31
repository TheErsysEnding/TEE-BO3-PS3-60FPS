"""t_anw.py [snap] [n] [seed]: whole pictures of the main thread with the animation step in the waits of the physics against the old order.
Random changes in every round: length of the time step, times / weights / goals / speeds / names of many animation nodes (more notes, scripts, nodes that are given back), pieces run early at random places of the window
(also outside the two waits), objects taken away or made new in the window. Compared: all memory at the end (without the part's own), and every start of a script or note: order, arguments, the fields of the node."""
import sys, random, struct, collections, time; QQ = sys.argv[1:]; sys.argv = ['x']; sys.path.insert(0, '@BO3@/build/wf1/r2_main'); from tst import *
snap = QQ[0] if QQ else 'fire'; N = int(QQ[1]) if len(QQ) > 1 else 20; seed = int(QQ[2]) if len(QQ) > 2 else 1; M32 = 0xffffffff
B, V = build('@BO3@/build/wf1/r2_main/p4/' + (QQ[3] if len(QQ) > 3 else 'live.json')); AN = 0x2c9e200; sy = base.SYM['r2_anj']; m = mach(snap, 'main', B, V['2']); R0 = m.regs.copy(); me = m.regs.r[13] & M32
W = {k: V[k] for k in V}; CODE = {a for a, w in V['1']}; H0, D0, N0 = 0x231e868, 0x22ce060, 0x27b38f0
u16 = lambda a: struct.unpack('>H', m.read(a, 2))[0]
m.option('cleanstack', 1); m.keep(); HK = []
def hk(a, **k): m.hook(a, **k); HK.append(a)
def clr():                                                 # only my own hooks: the bench has its own ones (waits for jobs, system calls)
    while HK: m.unhook(HK.pop())
def objects():
    """all objects of the step with a tree: (entity number, object, root node)"""
    cg = m.r32(0xf373f4); sn = m.r32(cg + 36); L = []; ents = m.r32(0xf373fc)
    for j in range(m.r32(sn + 11920)): L.append(m.r32(sn + 11936 + 376 * j))
    bits = m.r32(0xf36780, 16)
    for i in range(512):
        if bits[i >> 5] >> (31 - (i & 31)) & 1: L.append(m.r32(ents + 0x18e000 + 1592 * i + 592))
    out = []
    for num in L:
        h = u16(H0 + 2 * num)
        if not h: continue
        d = D0 + 160 * h; t = m.r32(d)
        if t and u16(t + 4): out.append((num, d, u16(t + 4)))
    return out
def nodes(r):
    out = []; q = [r]
    while q and len(out) < 40:
        i = q.pop(0); out.append(i); a = N0 + 64 * i
        c = u16(a + 56)
        while c and len(out) + len(q) < 40: q.append(c); c = u16(N0 + 64 * c + 54)
    return out
names = []
def change(rnd):
    """list of writes at 16e2c0, the same for both versions"""
    w = []; cg = m.r32(0xf373f4); t1 = m.r32(cg + 0x8eb8c); k = rnd.random(); O = objects()
    if k < .8: w.append((cg + 0x8eb90, struct.pack('>I', t1 - rnd.choice((8, 16, 17, 20, 33, 50, 100, 250, 400)))))
    p = rnd.choice((0, .05, .3, .8))
    if not names:
        for num, d, r in O:
            for i in nodes(r):
                x = u16(N0 + 64 * i + 42)
                if x: names.append(x)
    f = lambda x: struct.pack('>f', x)
    for num, d, r in O:
        for i in nodes(r):
            if rnd.random() >= p: continue
            a = N0 + 64 * i; q = rnd.random(); leaf = u16(a + 40)
            if q < .5: x = rnd.choice((0., .3, .5, .97, .99, .999)) + rnd.random() * .001; w += [(a + 8, f(x)), (a + 12, f(x))]
            if rnd.random() < .3: w.append((a + 28, f(rnd.choice((.25, .5, 1., 1., 2., 4.)))))
            if rnd.random() < .25: w += [(a + 16, f(rnd.choice((.001, .01, .05, .5)))), (a + 20, f(rnd.choice((0., 0., .5, 1.))))]
            if rnd.random() < .3: w.append((a + 24, f(rnd.choice((0.01, .5, 1.)))))
            if names and rnd.random() < .3: w.append((a + 42, struct.pack('>H', rnd.choice(names))))
            if rnd.random() < .3: w.append((a + 46, struct.pack('>h', rnd.choice((-1, 0, 1)))))
            if leaf and rnd.random() < .1: w += [(a + 32, struct.pack('>2H', *([rnd.randrange(5)] * 2)))]
    return w, O
PLACES = (0x16e2d8, 0x16e2e0, 0x16e510, 0x16e51c, 0x16e524, 0x16e530, 0x16e568, 0x16e5ac, 0x16e5bc, 0x16e5f0, 0x16e5fc, 0x16e61c, 0x16e6dc, 0x16e71c, 0x16e720, 0x16e79c)
busyat = [m.r32(m.r32(0xe13880)), m.r32(m.r32(0xe138b0))]; BA = [m.r32(0xe13880) + 24, m.r32(0xe138b0) + 24]
def run(new, w, plan, kill, seed):
    """plan: {place: number of pieces}, kill: {place: [(entity number, make a new one?)]}"""
    m.reset(); m.regs = R0.copy(); clr(); log = []; pc = [0, 0]
    for a, x in W['1' if new else '2']: m.write(a, struct.pack('>I', x))
    if new: m.write(AN, bytes(2304)); m.w32(AN + 8, me)
    def start(m):
        for a, b in w: m.write(a, b)
        return 'original'
    hk(0x16e2c0, py=start)
    def ev(kind):
        def f(m):
            r = m.regs.r; nd = r[5] & M32; log.append((kind, r[3] & M32, r[4] & M32, r[6] & 0xffff, (r[7] & 255, r[8] & 255) if kind else 0, (m.read(nd + 4, 4), m.read(nd + 42, 2), m.read(nd + 60, 4)) if nd else 0)); return 'original'
        return f
    if new: hk(sy['.o_n1'], py=ev(0)); hk(sy['.o_n2'], py=ev(1))
    else: hk(0x9c0c4, py=ev(0)); hk(0x98e90, py=ev(1))
    def piece(m):
        pc[1] += 1
        if pc[0] <= 1: [m.write(a, bytes(8)) for a in BA]
        pc[0] -= 1; return 'original'
    if new: hk(sy['.an_piece'], py=piece)
    def early(m, n):
        if n <= 0: return
        s = [m.read(a, 8) for a in BA] + [m.read(0xe490d4, 4)]; [m.write(a, struct.pack('>2I', 1, 1)) for a in BA]; m.w32(0xe490d4, 1); pc[0] = n
        m.call(sy['an_go']); [m.write(a, b) for a, b in zip(BA + [0xe490d4], s)]
    def place(a):
        def f(m):
            if new and plan.get(a): m.hook(0x2552c, void=True); early(m, plan[a]); m.unhook(0x2552c)#
            for num, mk in kill.get(a, ()):
                e = m.r32(0xf373fc) + 1592 * num; h = u16(H0 + 2 * num); d = D0 + 160 * h; mo = m.r32(m.r32(d + 8)) if h else 0
                m.call(0xb8c94, 0, num)
                if mk and mo: m.call(0xe623c, 0, num, m.read(e + 951, 1)[0], mo, 0, u16(e + 954) >> 4 & 15)
            return 'original'
        return f
    for a in PLACES: hk(a, py=place(a))
    if new:
        def realwait(m):                                    # the two real waits: as many pieces as the plan says
            a = (m.regs.lr & M32) - 4
            if a not in (0x1f37c, 0x20b28): return 'original'
            [m.write(x, bytes(8)) for x in BA]
            n = plan.get(a, 0)
            if n: [m.write(x, struct.pack('>2I', 1, 1)) for x in BA]; pc[0] = n
            return 'original'
        hk(sy['an_go'], py=realwait)
    r = go(m, 'main', snap); D = {a + i: b[i] for a, o, b in m.changed() for i in range(len(b)) if not (AN <= a + i < AN + 2304 or (a + i & ~3) in CODE or any(x <= a + i < x + 8 for x in BA))}
    st = m.r32(AN + 152, 4) if new else None; return r, D, log, st, pc[1], trees() if kill else None
def trees():
    """every object with its tree, node numbers replaced by the structure: {object: nested tuple}, number of free nodes"""
    NT = m.read(N0, 64 * 4096); ob = m.read(D0, 160 * 2048); out = {}; roots = set(); h = lambda a: NT[a] << 8 | NT[a + 1]
    def canon(i, dep=0):
        if dep > 20: return ('deep',)
        k = []; c = h(64 * i + 56); g = 0
        while c and g < 200: k.append(canon(c, dep + 1)); c = h(64 * c + 54); g += 1
        return (NT[64 * i:64 * i + 52], NT[64 * i + 60:64 * i + 64], tuple(k))
    for d in range(2048):
        t = struct.unpack_from('>I', ob, 160 * d)[0]
        if not t: continue
        r = m.read(t, 8); n = r[4] << 8 | r[5]; roots.add(t + 4); out[d] = (r[:4], r[6:], canon(n) if n else None)
    free = 0; c = h(54); seen = set()
    while c and c not in seen: seen.add(c); free += 1; c = h(64 * c + 54)
    return out, free, roots
SHOW = int(os.environ.get('SHOW', '0')); ONLY = [int(x) for x in os.environ.get('ONLY', '').split(',') if x]
tot = bad = 0; T = collections.Counter(); t0 = time.time()
if __name__ == '__main__':
    for i in ONLY or range(N):
        rnd = random.Random(seed * 1000 + i); m.reset(); m.regs = R0.copy(); clr()
        hk(0x16e2c0, stop=True); r = go(m, 'main', snap); w, O = change(rnd) if i else ([], objects()); clr()
        plan = {a: rnd.choice((0, 0, 0, 1, 2, 3, 10, 99)) for a in PLACES}; plan.update({0x1f37c: rnd.choice((0, 1, 3, 9, 99)), 0x20b28: rnd.choice((0, 1, 5, 99))}); kill = {}
        if i < 2: plan = {a: 0 for a in PLACES}; plan.update({0x1f37c: 99, 0x20b28: 99, 0x16e2d8: 99})
        if i % 3 == 2:
            for _ in range(rnd.randrange(1, 5)): kill.setdefault(rnd.choice(PLACES), []).append((rnd.choice(O)[0], rnd.random() < .5))
        a = run(0, w, plan, kill, i); b = run(1, w, plan, kill, i); tot += 1; T['notify'] += sum(x[0] == 0 for x in a[2]); T['note'] += sum(x[0] == 1 for x in a[2]); T['early objects'] += b[3][1]; T['early words'] += b[3][2]; T['written down'] += b[3][3]; T['pieces'] += b[4]; T['kills'] += sum(len(x) for x in kill.values())
        d = sorted({x & ~3 for x in set(a[1]) | set(b[1]) if a[1].get(x) != b[1].get(x)}); 
        if d and kill:                                          # objects were taken away or made in the window: nodes are given back in another order, so new nodes get other numbers. Everything else has to be the same
            q = a[5][2] | b[5][2]; rest = [x for x in d if not N0 <= x < N0 + 64 * 4096 and x not in q]; iso = a[5][0] == b[5][0] and a[5][1] == b[5][1]; T['other node numbers'] += 1
            if iso and not rest: d = []
            else: print('trees', iso, a[5][1], b[5][1], 'rest', ['%x' % x for x in rest][:10], [k for k in set(a[5][0]) | set(b[5][0]) if a[5][0].get(k) != b[5][0].get(k)][:5])
        ok = not d and a[2] == b[2] and a[0].stop == b[0].stop == 'ret'
        if not ok:
            bad += 1
            if SHOW and bad <= SHOW: m.reset(); w4 = lambda D, x: b''.join(bytes([D[1].get(x + q, None) if D[1].get(x + q) is not None else m.read(x + q, 1)[0]]) for q in range(4)).hex(); print(i, ' '.join('%x:%s/%s/%s' % (x, m.read(x, 4).hex(), w4(a, x), w4(b, x)) for x in d[:60]))
            if bad < 8: k = next((j for j, (x, y) in enumerate(zip(a[2], b[2])) if x != y), None); print('WRONG', i, a[0].stop, b[0].stop, len(d), ['%x' % x for x in d[:10]], 'starts', len(a[2]), len(b[2]), k, a[2][k] if k is not None else '', b[2][k] if k is not None else '', 'kills', kill, {('%x' % q): v for q, v in plan.items() if v}, m.where(b[0])[:200] if b[0].stop != 'ret' else '')
        if i < 2: print('round', i, 'instructions', a[0].n, b[0].n, 'starts', len(a[2]), 'state', b[3], 'pieces', b[4], flush=True)
    print(snap, tot, 'rounds,', bad, 'wrong;', dict(T), '%.0f s' % (time.time() - t0)); m.close(); sys.exit(bad > 0)
