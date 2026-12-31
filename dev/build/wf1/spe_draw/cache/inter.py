"""inter.py snap [seed=1] [slice=20000] [second=1] [old=0]: the drawing jobs run on six simulated SPEs in time slices of random length, next to everything else: from the moment they are queued, at every event of the main thread (a job is queued, a wait, between two other jobs), also through
the next picture as far as the replay gets.  Every value that comes out of the memory of lines is compared with main memory at the moment it is handed out (option 17 of spu.c)."""
import sys, random; sys.path[:0] = ['@BO3@/build/wf1/spe_draw/cache']; from cmp4 import *
P = set(P4)
class ISim(DSim):
    def __init__(s, snap, seed=1, sl=20000, nspe=6, **k): s.rnd = random.Random(seed); s.sl = sl; s.ctx = {}; s.nspe = nspe; s.ev = 0; s.on = False; s.inpump = False; s.steps = 0; s.over = collections.Counter(); super().__init__(snap, **k)
    def step(s):
        """one slice on one SPE; False: nothing to do"""
        m = s.m; no = 7 - s.rnd.randrange(s.nspe)
        if no not in s.ctx:
            L = [j for j in s.jobs if s.name(j) in P and s.can(j)]
            if not L:
                if not s.ctx: return False
                no = s.rnd.choice(sorted(s.ctx))
            else:
                j = L[0] if s.rnd.random() < .7 else s.rnd.choice(L); s.jobs.remove(j); s.counts(j, -1, 1); a = JOBAT + 0x80 * (40 + no); m.write(a, j.b); s.ctx[no] = [j, a, True, 0]
        j, a, first, n = s.ctx[no]; m.call(SPUOPT, 14, s.rnd.randrange(200, 2 * s.sl)); st = s.spustat + 0x100 * no; keep = m.regs.copy(); x = struct.unpack('>32I', j.b)
        r = m.call(SPUCALL, x[30], x[31], a, s.worker, st, s.spurs, s.wid, no) if first else m.call(SPUCALL, 0, 0, a, s.worker, st, s.spurs, s.wid, no, regs={'r11': 1})
        m.call(SPUOPT, 14, 0); v = r.r3 & 0xffffffff; m.regs = keep; s.ctx[no][2] = False; s.ctx[no][3] = n + 1; s.steps += 1; s.over[len(s.ctx)] += 1
        if v == 0x534c4943: return True
        if v == 0x59494c44: raise ppcrun.RunError('a drawing job sleeps')
        j.res = struct.unpack('>10Q', m.read(st, 80)); del s.ctx[no]; s.counts(j, 0, -1); s.fetch()
        if v: s.counts(j, 1, 0); s.jobs.append(j)
        else: s.done.append(j)
        return True
    def pump(s, n):
        if not s.on or s.inpump: return
        s.inpump = True; s.ev += 1
        try:
            for i in range(n):
                if not s.step(): break
        finally: s.inpump = False
    def push(s, m): r = super().push(m); s.pump(s.rnd.randrange(3)); return r
    def wake(s, m): r = super().wake(m); s.pump(s.rnd.randrange(3)); return r
    def run(s, j): s.pump(s.rnd.randrange(3)); r = super().run(j); s.pump(s.rnd.randrange(3)); return r
    def wait(s, m):
        sk = s.skip; s.pump(2); c = (m.regs.r[3] & 0xffffffff) or s.m.r32(G) + 0x58; t = m.regs.r[4]; idle = 0
        while s.pair(c) > t:                                                       # like the parent, but the drawing jobs go through the slices
            j = next((j for j in s.jobs if s.can(j) and s.name(j) not in s.skip and s.name(j) not in P), None)
            if j is None:
                if not s.step(): raise ppcrun.RunError('nothing can run while waiting for %x (%s)' % (c, MODS.get(c - 0x18, '?')))
                continue
            s.jobs.remove(j); ok = s.run(j); idle = 0 if ok else idle + 1
            if idle > 2 * len(s.jobs) + 5 and not s.step(): raise ppcrun.RunError('all jobs refuse')
        return 0
def go(snap, seed=1, sl=20000, second=True, W=None, sym=None, quiet=False):
    S = ISim(snap, seed, sl); m = S.m
    if W: patch(m, W)
    m.call(SPUOPT, 7); m.call(SPUOPT, 13, 0, 0, 1)
    if sym:
        for p, q in sym.items(): m.call(SPUOPT, 17, IMG[p][0], int(q['cgetw'], 16), int(q['cget4'], 16), int(q['cget1'], 16))
    S.on = True; r = S.picture(); assert r.stop == 'ret', str(r); n1 = sum(S.name(j) in P for j in S.done); q1 = S.steps; run = len(S.ctx); left = sum(S.name(j) in P for j in S.jobs); e2 = ''
    if second:
        S.skip.add('fx_marks_draw')
        try: r = S.picture(); e2 = 'second picture: %s' % r.stop
        except Exception as e: e2 = 'second picture ended early: %s' % str(e)[:110].replace('\n', ' ')
    q2 = S.steps; S.inpump = False
    for k in range(10 ** 6):
        if not S.step(): break
    m.call(SPUOPT, 17, 0, 0x41003000, 1); c = struct.unpack('>4Q', m.read(0x41003000, 32)); d = [j for j in S.done if S.name(j) in P]
    print('%s seed %d slice %d: %d drawing jobs, slices %d in picture 1, %d next to the second picture, %d after; jobs at the same time %s; %s | lines: %d reads, %d units of 16 bytes compared with main memory, DIFFERENT %d | %s' % (snap, seed, sl, len(d), q1, q2 - q1, S.steps - q2, dict(sorted(S.over.items())), e2, c[0], c[1], c[2], ' '.join('%s %.3f' % (n[2:], q[1] / 3.2e6) for n, q in sorted(stats(S).items()))), flush=True); return S, c
if __name__ == '__main__':
    A = [x for x in sys.argv[1:] if '=' not in x]; O = dict(x.split('=', 1) for x in sys.argv[1:] if '=' in x); sym = json.load(open(H + 'sym.json'))
    for sd in range(int(O.get('seed', 1)), int(O.get('seed', 1)) + int(O.get('n', 1))): go(A[0], sd, int(O.get('slice', 20000)), O.get('second', '1') == '1', words(False), sym)
    f = D + 'sim/out/oracle.bin'; b = open(f, 'rb').read() if os.path.exists(f) else b''
    for i in range(0, min(len(b), 48 * 12), 48): print('   %x kind %d address %x caller %x lines %s memory %s' % (*struct.unpack_from('<4I', b, i), b[i + 16:i + 32].hex(), b[i + 32:i + 48].hex()))
