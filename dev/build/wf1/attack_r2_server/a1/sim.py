"""sim.py: replay of a picture of the main thread WITH the SPE jobs: jobs are taken from the queue calls, PPE jobs run in ppcrun, SPE jobs in the plugin spu.c.
Sim(snap, elf, order='lazy'|'eager'): lazy = jobs run when somebody waits, eager = at once when they are issued."""
import sys, struct, json, os, re, collections, itertools
sys.path.insert(0, '@BO3@/src/ppc'); import ppcrun
D = '@BO3@/build/wf1/attack_r2_server/a1/'
ppcrun.OUT = D + 'out/'
T35 = '@BO3@/build/patch/zm_t35s.elf'
def segm(p):
    f = open(p, 'rb').read(); h = struct.unpack_from('>Q', f, 32)[0]; R = {}
    for i in range(struct.unpack_from('>H', f, 56)[0]):
        t, fl, o, v, q, fs, ms, al = struct.unpack_from('>IIQQQQQQ', f, h + 56 * i)
        if t == 1 and ms: R[v] = (f[o:o + fs], ms)
    return R
def newdata(m, elf):
    """data words that our build changes, its own work memory (zero), what it prepares at the end of the map load"""
    a, b = segm(ppcrun.ORIG)[0xdd0000][0], segm(elf)[0xdd0000][0]
    for i in range(0, len(a), 4):
        if a[i:i + 4] != b[i:i + 4]: m.write(0xdd0000 + i, b[i:i + 4])
    m.write(0x2c90e40, bytes(0x2ca0000 - 0x2c90e40)); j = elf[:-4] + '.parts.json'
    n35, nel = segm(T35)[0x2ca0000][0], segm(elf)[0x2ca0000][0]; k = 0                      # moved copies of the SPE programs: the snapshot holds the old ones, take over what this build changes
    for i in range(0, len(nel), 4):
        if n35[i:i + 4] != nel[i:i + 4]: m.write(0x2ca0000 + i, nel[i:i + 4]); k += 1
    print('words of the moved SPE programs taken from the build:', k)
    for n, q in json.load(open(j))['parts'].items():
        for k, v in q.get('sym', {}).items():
            if k == '.sb_build': m.call(int(v, 16), check=False)
MODS = {int(m[2], 16): m[0] for m in re.findall(r'^(\S+)\s+Typ (\d)\s+.*Satz ([0-9a-f]+)$', open('@BO3@/build/agent_main/mods.txt').read(), re.M)}
SPUCALL, SPUOPT, JOBAT = 0xdcff00, 0xdcff10, 0x41000000                              # hooked addresses in the unused room behind our code; memory for the running job
G = 0xe46480
QN = {0xe467d0: 'ppe', 0xe46850: 'spefront', 0xe46810: 'spe', 0xe46750: 'main+spe', 0xe46790: 'allfront', 0xe46890: 'allback'}
class Job:
    __slots__ = ('q', 'b', 'mod', 'grp', 'cond', 'val', 'nr', 'at', 'tries', 'by', 'res')
class Sim:
    def __init__(s, snap='fire', elf=None, order='lazy', skip=(), plugin=True):
        s.snap = snap; s.m = m = ppcrun.Machine(elf or ppcrun.ORIG, snap='@BO3@/logs/snap/' + snap); s.order = order; s.jobs = []; s.done = []; s.nr = 0; s.skip = set(skip); s.waits = []; s.depth = 0; s.log = None; s.spustat = 0x41002000; s.onjob = None; s.stop = None; s.skipped = collections.Counter(); s.sleeps = collections.Counter(); s.spudepth = 0
        m.map(JOBAT, 0x10000); m.map(0xc0000000, 0x0f000000); m.map(0x40300000, 0x10000); m.write(0x40300f20, b"\xff" * 4); m.thread('main'); m.quiet(); m.write(0x1238f8c, b'\0')
        if plugin: m.plugin(D + 'spu.c'); m.hook(SPUCALL, c='spu_job'); m.hook(SPUOPT, c='spu_opt')
        if elf and elf != ppcrun.ORIG:
            newdata(m, elf); a = json.load(open(elf[:-4] + '.parts.json'))['parts']['leaf_sys_jobadd']['sym']['ja_378']; a = int(a, 16); w = m.r32(a, 0x100); at = [a + 4 * i for i in range(0x100) if w[i] == 0x70600102 and w[i - 1] == 0x80660034]; assert at
            for x in at: m.hook(x, py=lambda m: (s.wake(m), 'original')[1])                    # the job is in the queue here
        m.hook(0x19158, py=s.wake); m.hook(0x9653f4, py=s.push); m.hook(0x192ec, py=s.wait); m.hook(0x5d7610, ret=1)
        w = m.r32(0xded9f8); s.worker = 0
        for i in range(m.r32(0xe46700)):
            if m.r32(w + 0xa0 * i + 0x24) & 0xfc: s.worker = w + 0xa0 * i; break
        m.map(0x41100000, 0x40000); N = 0x40000 // 0x90; b = bytearray(0x40000)                    # nodes for the queues: SPE jobs that issue jobs themselves use the real queues
        for i in range(N): struct.pack_into('>I', b, i * 0x90, 0x41100000 + (i + 1) * 0x90 if i < N - 1 else 0)
        m.write(0x41100000, bytes(b)); h = m.r32(G + 0x18); m.w32(h, 0x41100000); assert all(m.r32(q + 8) == h for q in QN); s.old = []
        for q in QN: s.old += s.drain(q)
        s.spurs, s.wid = m.r32(0xdeda0c), m.r32(0xe48980); s.q0 = {q: m.r32(q + 0x30) for q in QN}
    def clock(s, ms=25, game=20):
        m = s.m; x = m.r32(0xe04b90) + 0x2f4c; m.w32(x, m.r32(x) + game); m.option('tb', int((m.r32(0x22c7ba0) + m.r32(0x212b0c0) + ms) * 1000 * 79.8))
    # ---- queue
    def push(s, m):
        r = m.regs.r; j = Job(); j.q = (r[3] & 0xffffffff) - 8; j.b = m.read(r[4] & 0xffffffff, 128); x = struct.unpack('>32I', j.b); j.mod, j.grp, j.cond, j.val = x[3], x[4], x[5], x[6]; j.nr = s.nr; s.nr += 1; j.tries = 0; j.by = m.regs.lr & 0xffffffff; j.at = None; j.res = None
        if s.onjob: s.onjob(s, j)
        if s.name(j) in s.skip: s.counts(j, -1, 0); s.skipped[s.name(j)] += 1; return 0
        s.jobs.append(j)
        if s.order == 'eager' and s.name(j) not in s.skip and s.depth < 4 and s.can(j): s.jobs.remove(j); s.run(j)
        return 0
    def fetch(s):
        for q in QN:
            for k in s.drain(q):
                if s.onjob: s.onjob(s, k)
                if s.name(k) in s.skip: s.counts(k, -1, 0); s.skipped[s.name(k)] += 1
                else: s.jobs.append(k)
    def drain(s, q):
        R = []; m = s.m
        while m.call(0x965820, q + 8, JOBAT + 0x3000).r3 & 0xffffffff:
            j = Job(); j.q = q; j.b = m.read(JOBAT + 0x3000, 128); x = struct.unpack('>32I', j.b); j.mod, j.grp, j.cond, j.val = x[3], x[4], x[5], x[6]; j.nr = s.nr; s.nr += 1; j.tries = 0; j.by = 'spe'; j.at = None; j.res = None; R.append(j)
        return R
    def name(s, j): return MODS.get(j.mod, '%x' % j.mod)
    def can(s, j): return not j.cond or s.m.r32(j.cond) >= j.val
    def add(s, a, n): s.m.w32(a, (s.m.r32(a) + n) & 0xffffffff)
    def wake(s, m): s.fetch(); return 0                                                  # 19158: our own job function has put a job into the real queue
    def counts(s, j, lo, hi):                                                        # (queued, executing) of everything that counts this job
        g = s.m.r32(G)
        for a in (g + 0x58, j.mod + 0x18) + ((j.grp,) if j.grp else ()):
            if lo: s.add(a, lo)
            if hi: s.add(a + 4, hi)
        if lo: s.add(j.q + 0x30, lo)
    def run(s, j):
        m = s.m; s.counts(j, -1, 1); a = JOBAT + 0x80 * (8 + s.depth); m.write(a, j.b); s.depth += 1; x = struct.unpack('>32I', j.b); f = m.r32(j.mod + 8); keep = m.regs.copy()
        try:
            if x[0x78 // 4]:
                r = s.spu(j, x[0x78 // 4], x[0x7c // 4], a); j.res = struct.unpack('>10Q', m.read(s.spustat, 80)); v = r.r3
            else:
                t = m.regs.r[13] & 0xffffffff; old = m.r32(t - 0x7000), m.r32(t - 0x6ff8); m.w32(t - 0x7000, a); r = m.call(m.r32(f), a, regs={'r2': m.r32(f + 4)}); m.w32(t - 0x7000, old[0]); j.res = (r.n,); v = r.r3 & 0xffffffff
        finally: s.depth -= 1
        m.regs = keep; s.counts(j, 0, -1); j.tries += 1
        if x[0x78 // 4]:
            s.fetch()
        if v:
            s.counts(j, 1, 0); s.jobs.append(j); return False
        s.done.append(j)
        if s.log is not None: s.log.append(j)
        return True
    def spu(s, j, prog, size, a):
        try:
            no = s.spudepth; s.spudepth += 1; r = s.m.call(SPUCALL, prog, size, a, s.worker, s.spustat, s.spurs, s.wid, no); t = 0
            while r.r3 & 0xffffffff == 0x59494c44:
                s.sleeps[s.name(j)] += 1; s.fetch(); k = next((k for k in s.jobs if s.can(k) and s.name(k) not in s.skip), None); t += 1
                if k is None or t > 3000: raise ppcrun.RunError('SPE job waits for ever')
                s.jobs.remove(k); s.run(k); r = s.m.call(SPUCALL, 0, 0, a, s.worker, s.spustat, s.spurs, s.wid, no)
            s.spudepth -= 1; return r
        except ppcrun.RunError as e:
            t = s.m.call(SPUOPT, 5, check=False); raise ppcrun.RunError('%s job %s nr %d program %x: %s\ndone %s\nleft %s\nitem %s' % (e, s.name(j), j.nr, prog, t.msg, ' '.join('%s*%d' % (n, len(list(g))) for n, g in itertools.groupby(s.name(k) for k in s.done)), collections.Counter(s.name(k) for k in s.jobs), ' '.join('%08x' % v for v in struct.unpack('>32I', j.b))))
    def pair(s, a): return m64(s.m.read(a, 8))
    def wait(s, m):
        c = (m.regs.r[3] & 0xffffffff) or s.m.r32(G) + 0x58; t = m.regs.r[4]; s.waits.append((m.regs.lr & 0xffffffff, c, len(s.done))); idle = 0
        while s.pair(c) > t:
            j = next((j for j in s.jobs if s.can(j) and s.name(j) not in s.skip), None)
            if j is None: raise ppcrun.RunError('nothing can run while waiting for %x (%s)' % (c, MODS.get(c - 0x18, '?')))
            s.jobs.remove(j); ok = s.run(j); idle = 0 if ok else idle + 1
            if idle > 2 * len(s.jobs) + 5: raise ppcrun.RunError('all jobs refuse while waiting for %x (%s)' % (c, MODS.get(c - 0x18, '?')))
        return 0
    def picture(s, fn=0x1e4de4, *a, **k): s.clock(); return s.m.call(fn, *a, check=False, **k)
def m64(b): return struct.unpack('>Q', b)[0]
if __name__ == '__main__':
    A = sys.argv[1:]; S = Sim(A[0] if A else 'fire', order=A[1] if len(A) > 1 else 'lazy', skip=A[2].split(',') if len(A) > 2 else ()); r = S.picture(); print(r, S.m.where(r)[:600]); C = collections.OrderedDict()
    for j in S.done:
        k = S.name(j); q = C.setdefault(k, [0, 0, 0, 0, 0, 0, 0, 0]); q[0] += 1; q[7] += j.tries
        if len(j.res) > 1:
            for i in range(6): q[1 + i] += j.res[i]
        else: q[2] += j.res[0]
    print('%-26s %5s %9s %9s %9s %6s %6s %6s' % ('job', 'jobs', 'ms', 'instr', 'dma ms', 'gets', 'puts', 'atom'))
    for k, q in C.items(): print('%-26s %5d %9.3f %9d %9.3f %6d %6d %6d tries %d' % (k, q[0], q[1] / 3.2e6, q[2], q[3] / 3.2e6, q[4], q[5], q[6], q[7]))
    print('skipped', dict(S.skipped)); print('sleeps', dict(S.sleeps)); print('left', collections.Counter(S.name(j) for j in S.jobs))
