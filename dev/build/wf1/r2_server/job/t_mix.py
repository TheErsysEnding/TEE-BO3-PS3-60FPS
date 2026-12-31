"""t_mix.py [schedules] [defs]: several threads at the same time, mixed instruction by instruction (random slices of 1..100 instructions), every thread with its own registers, stack, thread memory and reservation
(a store of one thread into the reserved line of another one takes that reservation away, like on the real processor).  Old and new functions run against each other.
 lock: sums under the lock must be exact.  strings: the number of references must be exact, the string is freed exactly once.  jobs: every job is taken out exactly once with the right content, no node lost, counters right."""
import os; os.environ['PPCSTEP'] = '1'          # stop at every single instruction
import nonet; from base import *
import random
N = int(sys.argv[1]) if len(sys.argv) > 1 else 200; DEFS = {k: 1 for k in sys.argv[2].split(',')} if len(sys.argv) > 2 and sys.argv[2] else {}; R = random.Random(21); BAD = os.environ.get('BAD')
C = json.load(open(HERE + 'part.json')); C['parts']['jobadd']['files'] = [os.environ.get('SRC', HERE + 't0.S')]; F_ = HERE + 'ppcout/part_x_%d.json' % os.getpid(); json.dump(C, open(F_, 'w')); B_, P_, S = parts(F_, only=['jobadd']); nerr = 0; K = collections.Counter(); LK = 0x2612c2c; ENDS = (0x1af3fc, 0x1af5d0, 0x1b0148, 0x1b79b4)
def new(old=0):
    m = server() if old != 'job' else mainthread(); [m.hook(h, 0, args=0, log=False) for nm, h in m._imp.items() if m.hooks[h][0] == ppcrun.HK_STOP]; [m.syscall(nr, ret=0, log=False) for nr in range(1, 1000) if nr not in ppcrun.SYSCALLS or ppcrun.SYSCALLS[nr][1] is None]; m.map(0xe8000000, 0x100000); m.write(0xe8000000, bytes(0x100000)); m.hook(0x5d60e0, 0, args=0); install(m, B_, P_); m.hook(0xdc3b84, 0) if 0 else None
    for x in (BAD.split(',') if BAD else []): a, w = x.split('='); s, o = a.split('+'); m.w32(S[s] + int(o, 16), int(w, 16)); print('damaged', x)
    [m.hook(e, stop=True, name='end') for e in ENDS]; m.keep(); return m
class T:
    """one thread: list of operations (function, arguments, registers)"""
    def __init__(t, m, k, ops): t.m, t.k, t.ops, t.res = m, k, ops, []; t.sp = 0xe8010000 + 0x10000 * k - 0x1000; t.tls = 0xe8080000 + 0x10000 * k + 0x8000
def run(m, th, sl):
    L = [(t, o) for t in th for o in t.ops]; k, live, q = m.mixed([(t.k, m.start(o[0], o[1], regs={'r1': t.sp, 'r13': t.tls, **o[2]})) for t, o in L], R.randrange(1, 1 << 32), sl, 3 * 10 ** 5)
    if live:
        for (t, o), x in zip(L, q): print('  thread', t.k, x[0], 'slices', x[1], 'instructions', x[2], 'pc %x lr %x' % (x[3].pc, x[3].lr), 'r3 %x r4 %x r5 %x r8 %x r9 %x' % tuple(x[3].r[i] & M32 for i in (3, 4, 5, 8, 9)), {k: hex(v) if isinstance(v, int) else v for k, v in o[2].items()}, 'sp %x tls %x own45 %d' % (t.sp, t.tls, m.r32(t.tls - 28368)))
        print('lock 45: %x' % m.r32(0x2612ce0), 'sizes', sl); raise SystemExit('endless')
    K['slices'] += k; K['instructions'] += sum(x[2] for x in q)
    for (t, o), x in zip(L, q):
        if not (x[0] == 'ret' or x[3].pc in ENDS): raise SystemExit('thread %d: %s at %x' % (t.k, x[0], x[3].pc))
        t.res.append((o, x[3].r[3] & M32, x))
def fail(*a):
    global nerr
    nerr += 1; nerr < 8 and print('DIFFERENT', *a)
SL = [[1], [1, 2, 3], [1, 2, 5, 9, 20], [3, 10, 40, 100], [1, 60], [250, 400, 3]]
W = sys.argv[3].split(',') if len(sys.argv) > 3 else ['job']
if 'lock' in W:
    m = new()
    for i in range(N):
        k = R.choice([2, 2, 3, 4]); n = R.choice([1, 2, 4]); nr = R.choice([0, 45, 139]); th = [T(m, j, [(S[R.choice(['cs_new', 'cs_new', 'cs_old'])], (0xe8070000 + 0x100 * j, n, 0xe8078000, nr), {})]) for j in range(k)]; run(m, th, R.choice(SL)); v = m.r32(0xe8078000), m.r32(LK + 4 * nr), [m.r32(t.tls - 28548 + 4 * nr) for t in th], [m.r32(t.tls - 28652) for t in th]; K['lock'] += 1
        if v != (3 * k * n, 0, [0] * k, [0] * k): fail('lock', k, n, nr, v)
        m.reset()
    m.close(); print('lock', nerr, dict(K))
if 'str' in W:
    m = new(); TB = m.r32(0x10e17a4); tab = np.frombuffer(m.read(TB, 20 * 65536), '>u4').reshape(-1, 5); c = tab[:, 0] & 0xffff; used = [i for i in range(1, 65536) if c[i] and tab[i, 0] >> 16]; V = 0xe8070000; good = []
    def op(k, s, t, cell):
        b = {'a': 0x1af344, 'b': 0x1af514, 'c': 0x1b0008, 'd': 0x1b7548}[k]; m.write(cell, struct.pack('>4I', s << 16 | 77, 2, t << 16 | 99, 2)); rg = {'a': {'r31': cell, 'r30': 0, 'r29': 0x77}, 'b': {'r30': cell, 'r31': 0, 'r29': 0x77}, 'c': {'r30': s, 'r28': 0x4711, 'r31': 0, 'r29': 9}, 'd': {'r29': cell, 'r28': cell + 8, 'r31': 0, 'r26': 1, 'r25': 0x1234, 'r27': 5, 'r30': 6}}[k]; return (None, (), {**rg, 'pc': b, 'lr': 0xfffffff0})
    q = [m.r32(0x1103980 + 256 * k) for k in range(2)]; real = set()          # numbers that stand as strings in the variables of the scripts: these are beginnings of strings
    for a in q:
        raw = np.frombuffer(m.read(a, 28 * 65000), '>u4').reshape(-1, 7); y = raw[:, 1] >> 19 & 31; real |= {int(x) for x in raw[(y == 2) | (y == 3), 0] >> 16 if c[x]}
    good = sorted(real); print(len(good), 'real strings')
    for i in range(N):
        k = R.choice([2, 2, 3, 4]); n = R.choice([1, 2, 3]); s, u = R.sample(good, 2); kinds = [[R.choice('abcd') for _ in range(n)] for _ in range(k)]; ns = sum(x != 'x' for y in kinds for x in y); nu = sum(x == 'd' for y in kinds for x in y); last = R.random() < .5; c0 = ns + (0 if last else 5); two = R.random() < .4; c1 = nu + (0 if last and nu and two else 3); both = last and nu and two
        for x, y in ((s, c0), (u, c1)): m.w32(TB + 20 * x, int(tab[x, 0]) & 0xffff0000 | y)
        ops = [[op(x, s, u, V + 0x100 * j + 0x20 * z) for z, x in enumerate(y)] for j, y in enumerate(kinds)]; m.keep(); q = []
        for w in (0, 1):
            if w: run(m, [T(m, j, list(o)) for j, o in enumerate(ops)] + ([T(m, 7, [(S['rf_add'], (TB + 20 * s, 9), {})])] if not last else []), R.choice(SL))
            else:                                         # one after the other
                e = [m.go(m.start(None, (), regs={'r1': 0xe8008000, 'r13': 0xe8088000, **o[2]}), 10 ** 6, False).regs.pc in ENDS for y in ops for o in y]
                if not all(e): break
                if not last: m.call(S['rf_add'], TB + 20 * s, 9)
            q.append({(a + z, nn[z]) for a, oo, nn in m.changed(ignore=[(0x10000, 0xdd0000), (0xe8000000, 0xe8070000), (0xe8080000, 0xe8100000)]) for z in range(len(nn)) if nn[z] != oo[z]}); q.append((m.r32(TB + 20 * s) & 0xffff, m.r32(TB + 20 * u) & 0xffff, m.r32(LK + 180))); m.reset()
        if not all(e): K['skipped, the functions do not end one after the other either'] += 1; m.reset(); print('  hangs', kinds, last, s, u, c0, c1, e) if K['skipped, the functions do not end one after the other either'] < 4 else 0; continue
        K['strings, %s' % ('both freed' if both else 'freed' if last else 'kept')] += 1
        if both: q[0] = q[2] = 0              # both strings freed: the order in the free lists depends on who was first
        if q[0] != q[2] or q[1] != q[3]: fail('strings', kinds, last, q[1], q[3], [(hex(a), v) for a, v in sorted(q[0] ^ q[2])[:8]])
        for x in (s, u): m.w32(TB + 20 * x, int(tab[x, 0]))
        m.keep()
    m.close(); print('strings', nerr, dict(K))
if 'job' in W:
    m = new('job'); FREE = 0xe464a0; Q = 0xe46810; D = [0xe0d000, 0xe0d060, 0xe0cf10, 0xe0ce50]          # not the 224 byte kind: its buffer comes from an old function under a system mutex, which does not exclude anybody in this model
    AR = 0xe8070000
    b = struct.pack('>12I', 0, 0, 0, m.r32(0xe0d000), 0, 0, 0, 0xe0d000, 0, 0x2552200, 0xe13740, 0xe137c0) + bytes(80); m.write(0xe8078000, b)
    for k in range(40): m.call(0x9653f4, Q + 8, 0xe8078000, limit=10 ** 6)
    while m.call(0x965820, Q + 8, 0xe8079000, limit=10 ** 6).regs.r[3] & M32: pass
    m.keep(); sz = {d: m.r32(d + 4) for d in D}
    def chain(a): L = []; n = m.r32(a); return [L.append(n) or (n := m.r32(n)) for _ in iter(lambda: n, 0)] and L or []
    def walk(): h, t = m.r32(Q + 24), m.r32(Q + 32); u = []; n = h; f = []; x = m.r32(FREE); exec('') ; return h, t
    def lst(n):
        L = []
        while n and len(L) < 5000: L.append(n); n = m.r32(n)
        return L
    base = sorted(lst(m.r32(FREE)) + lst(m.r32(Q + 24))); cn = lambda: [m.r32(d + 8) for d in D] + [m.r32(0xe464d8), m.r32(Q + 48)]; c0 = cn()
    for i in range(N):
        HARD = 'JOBHARD' in os.environ; kp = R.choice([2, 2, 3]); kc = R.choice([0, 1, 1, 2]) if not HARD else R.choice([2, 3]); few = HARD or R.random() < .4; per = [1, 2, 3] if not HARD else [3, 5, 8]; tag = 0; want = []; th = []; direct = 0
        if few:                                          # nearly no free nodes: the same nodes come back at once (that is what the numbers in the links are for)
            L = lst(m.r32(FREE)); keepn = max(per) * kp + 2 if not HARD else 8 * kp + 1; m.w32(L[min(len(L) - 1, keepn)], 0); m.keep(); bs = sorted(lst(m.r32(FREE)) + lst(m.r32(Q + 24)))
        else: bs = base
        for j in range(kp):
            ops = []
            for z in range(R.choice(per)):
                d = R.choice(D); tag += 1; ar = AR + 0x1000 * j + 0x200 * z; body = struct.pack('>I', 0xabc00000 + tag) + bytes(R.randrange(256) for _ in range(sz[d] - 4)); m.write(ar, body); want.append((d, body)); 
                if R.random() < .3:                       # the old function 17700 with a finished job, at the same time
                    d = 0xe0d060; body = body[:4] + bytes(R.randrange(256) for _ in range(sz[d] - 4)); want[-1] = (d, body); jb = ar + 0x100; m.write(jb, struct.pack('>12I', 0, 0, 0, m.r32(d), 0, 0, 0, d, 0, 0x2552200, 0xe13740, 0xe137c0) + body + bytes(80 - len(body))); ops.append((0x17700, (jb, Q), {})); direct += 1
                else: ops.append((R.choice([0x61e378, 0x61e210]), (d, ar, 0, 0), {}))
            th.append(T(m, j, ops))
        got = []
        for j in range(kp, kp + kc): th.append(T(m, j, [(0x965820, (Q + 8, 0xe807a000 + 0x1000 * (j - kp) + 0x100 * z), {}) for z in range(R.choice([1, 2, 4]) if not HARD else 8)]))
        m.keep(); run(m, th, R.choice(SL if not HARD else [[1, 300], [1, 2, 3, 400], [1, 1, 1, 1, 200, 600], [5, 150], [1, 2]])); buf = 0xe807f000
        take = lambda a: (struct.unpack('>I', m.read(a + 28, 4))[0], (m.read(a + 48, 72), m.r32(a + 4)))
        for t in th[kp:]: got += [take(o[1][1]) for o, r3, r in t.res if r3]
        ok = True; u = lst(m.r32(Q + 24)); tail = m.r32(Q + 32); ok &= tail in u; al = sorted(lst(m.r32(FREE)) + u); ok &= al == bs and len(set(al)) == len(al)
        while m.call(0x965820, Q + 8, buf, limit=10 ** 6, regs={'r1': 0xe8008000}).regs.r[3] & M32: got.append(take(buf))
        g = sorted((d, b[0][:sz[d]] if sz.get(d, 0) <= 72 else m.read(b[1], sz[d])) for d, b in got); w = sorted(want); now = cn(); wc = [c0[z] + sum(x[0] == D[z] for x in want) for z in range(4)]; wc[1] -= direct; wc += [c0[4] + len(want), c0[5] + len(want)]; K['jobs%s' % (' few nodes' if few else '')] += 1; K['jobs taken while others add'] += len(want) - 0
        if not ok or g != w or now != wc: fail('jobs', kp, kc, few, ok, len(g), len(w), g == w, now, wc, len(al), len(bs))
        m.reset()
        if few: m.w32(L[min(len(L) - 1, keepn)], L[min(len(L) - 1, keepn) + 1] if keepn + 1 < len(L) else 0); m.keep()
    m.close(); print('jobs', nerr)
print(dict(K)); print('OK' if not nerr else 'ERRORS %d' % nerr)
