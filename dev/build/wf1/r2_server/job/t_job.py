"""t_job.py [n] [defs]: adding jobs, old against new: single calls of all kinds seen in the game with random arguments, chains, failing stwcx., and another thread that does a whole operation at every single instruction of the new function"""
import nonet; from base import *
import random
N = int(sys.argv[1]) if len(sys.argv) > 1 else 300; DEFS = {k: 1 for k in sys.argv[2].split(',')} if len(sys.argv) > 2 and sys.argv[2] != '-' else {}; BAD = os.environ.get('BAD'); R = random.Random(11)
C = json.load(open(HERE + 'part.json')); C['parts']['jobadd']['files'] = [os.environ.get('SRC', HERE + 't0.S')]
if DEFS: C['parts']['jobadd']['defs'] = DEFS
json.dump(C, open(HERE + 'ppcout/part_t_%d.json' % os.getpid() + '', 'w')); B_, P_, S = parts(HERE + 'ppcout/part_t_%d.json' % os.getpid() + '', only=['jobadd']); A = mainthread(); B = mainthread(); install(B, B_, P_); sa, sb = [], []; quiet(A, sa); quiet(B, sb)
for x in (BAD.split(',') if BAD else []): a, w = x.split('='); s, o = a.split('+'); B.w32(S[s] + int(o, 16), int(w, 16)); print('damaged', x)
KIND = [int(x, 16) for x in 'e0d000 e0d060 e0ce20 e0d030 e0b930 dff1a0 e0ce50 e0ceb0 e0ce80 e0cee0 e0b900 dff140 e0cf10 e0cf70 e0cf40 e0cc40 e0ca30 e0caa0 e0cb10 e0cb40 dff0c0 e0cfd0 dfef80 e0cca0 e0cc70 e0ccd0 e06460 e0cfa0 e0b990 e0d090 e0cb70'.split()]
AR, CO, GR = 0x02c97a00, 0x02c97b80, 0x02c97b90; FREE = 0xe464a0; Q0 = (0xe46750, 0xe46790, 0xe467d0, 0xe46810); nerr = 0; K = collections.Counter()
# made up kinds: every size 1..200, all combinations of the fields of the type that decide something, own queue or none
SY = 0xe8000000; SYN = []
for m in (A, B): m.map(SY, 0x10000)
for k in range(12): t = A.read(A.r32(0xe0d000), 48); w = [R.choice([0, 0x1000 + 16 * k]), R.choice([0, 0xe465d8, 0x7fffffff]), R.choice([0, 0x25521d1, 0x80000003])]; [m.write(SY + 64 * k, t[:8] + struct.pack('>3I', *w) + t[20:]) for m in (A, B)]
for z in range(1, 201):
    d = SY + 0x1000 + 32 * z; b = struct.pack('>6I', SY + 64 * R.randrange(12), z, R.randrange(1 << 32), 0, 0, R.choice([0, 0, *Q0])) + bytes(8); SYN += [d] * (3 if z <= 80 else 1); [m.write(d, b) for m in (A, B)]
def nodes(m, a): L = []; n = m.r32(a); 
def size(m, d): return m.r32(d + 4)
def mask(node, sz): return (node + 64 + (sz if sz <= 72 else 0), node + 64 + 72)
IG = [(0x10000, 0xdd0000), (0xd0000000, 0xd0300000), (0xe0000000, 0xe0100000)]
def state(m, ig): return {(a, n) for a, o, n in m.changed(ignore=IG + ig)}
def bytesof(m, ig): return {(a + i, n[i]) for a, o, n in m.changed(ignore=IG) for i in range(len(n)) if o[i] != n[i] and not any(x <= a + i < y for x, y in ig)}
def one(m, fn, a): r = m.call(fn, *a, limit=10 ** 6, check=False); return (r.stop, r.abi if r.ok else m.where(r)), r
def randcall():
    d = R.choice(KIND) if R.random() < .4 else R.choice(SYN); al = R.choice([0, 0, 4, 8, 12, 0]) if size(A, d) & 3 == 0 else R.randrange(16); ar = AR + al; q = R.choice([0, 0, 0, 0] + list(Q0)); g = R.choice([0, 0, GR]); c = R.choice([0, 0, CO]); f = R.choice([0x61e378, 0x61e210, 0x61e514, 0x61e3a0]); junk = R.randrange(1 << 32) << 32 if R.random() < .3 else 0
    return f, d, {0x61e378: (d, ar, c), 0x61e210: (d, ar, q, c), 0x61e514: (d, ar, g, c), 0x61e3a0: (d, ar, g, q, c)}[f]
def fill():
    b = bytes(R.randrange(256) for _ in range(0x180)); c = struct.pack('>6I', R.randrange(1 << 32), R.randrange(1 << 32), 0, 0, R.randrange(100), R.randrange(100))
    for m in (A, B): m.write(AR, b); m.write(CO, c)
    # rubbish in the first free nodes (link and number stay): nothing may be left out because it stood there already
    n = A.r32(FREE); j = [bytes(R.randrange(256) for _ in range(128)) for _ in range(3)]
    for x in j:
        if n and A.r32(FREE) == B.r32(FREE): [m.poke(n + 16, x) for m in (A, B)]; n = A.r32(n)
def fail(*a):
    global nerr
    nerr += 1; (nerr < 8) and print('DIFFERENT', *a)
def singles(n, what):
    for i in range(n):
        fill(); f, d, a = randcall(); node = A.r32(FREE); x, ra = one(A, f, a); y, rb = one(B, f, a); ig = [mask(node, size(A, d))]; p, q = bytesof(A, ig), bytesof(B, ig); K[what] += 1
        if x != y or p != q or not ra.ok or [s[0] for s in sa] != [s[0] for s in sb]: fail(what, hex(f), hex(d), [hex(v) for v in a], x, y, sorted((hex(k), v) for k, v in p ^ q)[:8])
        if i == 0: print('  one call: instructions %d -> %d' % (ra.n, rb.n))
        A.reset(); B.reset(); sa.clear(); sb.clear()
def queues(m):
    """all jobs in the four queues, taken out with the old function 965820"""
    o = []
    for q in Q0:
        while 1:
            r = m.call(0x965820, q + 8, 0x02c97c00, limit=10 ** 6)
            if not r.regs.r[3] & M32: break
            b = m.read(0x02c97c00, 128); w = struct.unpack('>12I', b[:48]); sz = m.r32(w[7] + 4) if w[7] else 0; o.append((q, w if sz <= 72 else w[:1] + w[2:], b[48:48 + sz] if sz <= 72 else m.read(w[1], sz), b[120:128]))
            if len(o) > 3000: return o + ['endless']
    return o
def chains(n, what):
    for i in range(n):
        for k in range(R.choice([3, 20, 60])):
            fill(); f, d, a = randcall(); K[what] += 1; x, y = one(A, f, a)[0], one(B, f, a)[0]
            if x != y: fail(what, x, y)
        p, q = queues(A), queues(B)
        if p != q: fail(what, len(p), len(q), [(u, v) for u, v in zip(p, q) if u != v][:2])
        A.reset(); B.reset(); sa.clear(); sb.clear()
# the snapshot has only one free node left: let the old function make some and take the jobs out again (both machines the same way)
for m in (A, B):
    b = struct.pack('>12I', 0, 0, 0, m.r32(0xe0d000), 0, 0, 0, 0xe0d000, 0, 0x2552200, 0xe13740, 0xe137c0) + bytes(80); m.write(0x02c97d00, b)
    for k in range(40): m.call(0x9653f4, 0xe46818, 0x02c97d00, limit=10 ** 6)
    while m.call(0x965820, 0xe46818, 0x02c97c00, limit=10 ** 6).regs.r[3] & M32: pass
    m.keep()
sa.clear(); sb.clear()
singles(N, 'single'); print('singles', nerr); chains(max(4, N // 40), 'chain'); print('chains', nerr)
for n in (2, 3, 4, 5, 7):
    for m in (A, B): m.option('scfail', n)
    singles(N // 6, 'stwcx fails'); chains(2, 'chain, stwcx fails')
for m in (A, B): m.option('scfail', 0)
print('failing stwcx', nerr)
# free list empty: the old function has to make new nodes; tail behind: another thread has linked but not moved the pointer
FR = B.read(FREE, 8)
for m in (A, B): m.write(FREE, bytes(8)); m.keep()
for i in range(10):
    fill(); f, d, a = randcall(); x, ra = one(A, f, a); y, rb = one(B, f, a); K['free list empty'] += 1; p, q = queues(A), queues(B)
    if x != y or p != q or not ra.ok: fail('empty', x, y, len(p), len(q))
    A.reset(); B.reset()
print('free list empty', nerr); A.close()
# from here on only the new code: consistency when other threads work in between
def walk(m):
    """(free nodes, nodes in the queues, last pointer fine)"""
    f = []; n = m.r32(FREE)
    while n and len(f) < 5000: f.append(n); n = m.r32(n)
    u = []; ok = True
    for q in Q0:
        h, t = m.r32(q + 8 + 16), m.r32(q + 8 + 24); c = []; n = h
        while n and len(c) < 5000: c.append(n); n = m.r32(n)
        u += c; ok &= t in c[-2:]
    return f, u, ok
def job(m, tag): d = 0xe0d000; t = m.r32(d); b = struct.pack('>12I', 0, 0, 0, t, 0, 0, 0, d, tag, 0x2552200, 0xe13740, 0xe137c0) + struct.pack('>I', tag) * 18 + bytes(8); m.poke(0x02c97d00, b); return 0x02c97d00
d = 0xe0d000; q = 0xe46810; B.write(FREE, B.read(FREE, 8)); B.reset(); B.w32(0x02c97e00, 0); m = B
def restore(): m.reset()
m.write(FREE, FR); m.keep(); base = walk(m); print('nodes: free %d, in queues %d, fine %s' % (len(base[0]), len(base[1]), base[2]))
def another(op):
    def h(mm):
        if st['done']: return 'original'
        st['done'] = 1; keep = mm.regs.copy()
        if op in ('put', 'putput'):
            for k in range(1 if op == 'put' else 2): mm.call(0x17700, job(mm, 0x5000 + k), q, limit=10 ** 6)
        elif op == 'get': st['got'].append(mm.call(0x965820, q + 8, 0x02c97c00, limit=10 ** 6).regs.r[3] & M32); st['job'] = mm.read(0x02c97c00, 128)
        elif op == 'putget': mm.call(0x17700, job(mm, 0x5000), q, limit=10 ** 6); st['got'].append(mm.call(0x965820, q + 8, 0x02c97c00, limit=10 ** 6).regs.r[3] & M32); st['job'] = mm.read(0x02c97c00, 128)
        elif op == 'getput': st['got'].append(mm.call(0x965820, q + 8, 0x02c97c00, limit=10 ** 6).regs.r[3] & M32); st['job'] = mm.read(0x02c97c00, 128); mm.call(0x17700, job(mm, 0x5000), q, limit=10 ** 6)
        return 'original'
    return h
def content(m): L = []; [L.append((w[8], struct.unpack('>3I', b))) for qq, w, b, e in queues(m) if qq == q]; return L
# the path of one normal call: all addresses that are reached
m.option('mode', 1); m.clearprofile(); m.write(AR, struct.pack('>3I', 0x111, 0x222, 0x333) + bytes(100)); m.keep(); r = m.call(0x61e378, d, AR, 0, limit=10 ** 6); PA = [a for a in sorted(m.profile().addr) if 0xd30000 <= a < 0xd30000 + len(B_[0][1])]; m.reset(); m.option('mode', 0); print(len(PA), 'instructions of the new code on the normal way,', r.n, 'run')
cnt = [m.r32(d + 8), m.r32(m.r32(d) + 24), m.r32(0xe464d8), m.r32(q + 48)]; st = {}
for before in ((0, 1, 3) if 'LONG' in os.environ else (0, 1)):
    for op in (('put', 'putput', 'get', 'putget', 'getput') if 'LONG' in os.environ else ('put', 'getput')):
        for a in PA:
            st.update(done=0, got=[], job=None); 
            for k in range(before): m.call(0x17700, job_ := (m.write(0x02c97d00, struct.pack('>12I', 0, 0, 0, m.r32(d), 0, 0, 0, d, 0x7000 + k, 0x2552200, 0xe13740, 0xe137c0) + struct.pack('>I', 0x7000 + k) * 18 + bytes(8)), 0x02c97d00)[1], q, limit=10 ** 6)
            m.hook(a, py=another(op), args=0); r = m.call(0x61e378, d, AR, 0, limit=10 ** 6, check=False); m.unhook(a); f, u, ok = walk(m); K['other thread'] += 1
            puts = {'put': 1, 'putput': 2, 'get': 0, 'putget': 1, 'getput': 1}[op] + before; now = [m.r32(d + 8), m.r32(m.r32(d) + 24), m.r32(0xe464d8), m.r32(q + 48)]; want = [cnt[0] + 1, cnt[1] + 1 + puts, cnt[2] + 1 + puts, cnt[3] + 1 + puts]
            L = content(m); tags = sorted([x[1][0] for x in L] + [struct.unpack('>I', st['job'][48:52])[0] for g in st['got'] if g]); exp = sorted([0x111] + [0x7000 + k for k in range(before)] + [0x5000 + k for k in range(puts - before)])
            if not r.ok or not ok or len(f) + len(u) != len(base[0]) + len(base[1]) or len(set(f + u)) != len(f + u) or now != want or tags != exp or not st['done'] or any(x[1] != (0x111, 0x222, 0x333) for x in L if x[1][0] == 0x111): fail('other thread', op, before, hex(a), r.stop, ok, len(f), len(u), now, want, [hex(x) for x in tags], [hex(x) for x in exp])
            m.reset()
print('other thread at every instruction', nerr); print(dict(K)); B.close(); print('OK' if not nerr else 'ERRORS %d' % nerr)
