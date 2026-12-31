"""sched.py: replay of a picture with a clock: 6 SPEs, helper thread, main thread with the cost model of ppcrun.  Jobs change the memory when they start, their counters go down when they end."""
import sys, heapq; sys.path.insert(0, '@BO3@/build/wf1/spe_draw/sim'); from sim import *
MS = 3.2e6; LAZY = {'fx_spawn', 'nuge_physics', 'nuge_physics_collision', 'r_stream_alloc'}                    # these poll memory that others change: only when somebody waits
class Sched(Sim):
    def __init__(s, snap='fire', elf=None, nspe=6, helper=0.0, main=1.0, over=6.0, base=None, prio=None, **k):
        s.t = 0.0; s.who = 'main'; s.ready = False; s.spe = []; s.fin = []; s.events = []; s.sl = []; s.hfree = 0.0; s.over = over * 3200; s.hspeed = helper; s.mspeed = main; s.nested = 0; s.extra = 0.0; s.prio = prio or {}; s.seq = 0; s.lines = []
        super().__init__(snap, elf, order='lazy', skip=['entity_offload_spu', 'r_draw_depth', 'r_draw_lit', 'r_draw_lit_bsp', 'r_draw_lit_static_model', 'r_shaderpatch_ps3'], **k); s.spe = [0.0] * nspe; m = s.m; real = m._parse
        def parse(d):
            t = real(d); s.t += t.cyc * (s.mspeed if s.who == 'main' else 1); return t
        m._parse = parse; m.option('mode', 2); s.ready = True
    # queue order of a job: smaller first
    def rank(s, j):
        n = s.name(j); q = QN.get(j.q, '?'); return (s.prio.get(n, {'allfront': 0, 'spefront': 1}.get(q, 2)), j.nr)
    def isspe(s, j): return struct.unpack_from('>I', j.b, 0x78)[0] != 0
    def push(s, m):
        n = len(s.jobs); r = Sim.push(s, m)
        for j in s.jobs[n:]: j.at = 1e18 if s.name(j) in LAZY else s.t; s.events.append((s.t, 'issue', s.name(j), j.nr, s.who))
        if not s.nested: s.sync(s.t)
        return r
    def wake(s, m):
        n = len(s.jobs); s.fetch()
        for j in s.jobs[n:]: j.at = 1e18 if s.name(j) in LAZY else s.t; j.by = s.who; s.events.append((s.t, 'issue', s.name(j), j.nr, s.who))
        if not s.nested: s.sync(s.t)
        return 0
    def finish(s, T):
        while s.fin and s.fin[0][0] <= T: t, k, j = heapq.heappop(s.fin); s.counts(j, 0, -1)
    def runspe(s, j, T):
        """memory changes now, counters: queued -1, executing +1; end in s.fin"""
        s.counts(j, -1, 1); s.nested += 1; keep = s.t, s.who; a = JOBAT + 0x80 * (8 + s.depth); s.m.write(a, j.b); s.depth += 1; x = struct.unpack('>32I', j.b); s.extra = 0.0; s.jobstart = T; kr = s.m.regs.copy()
        try: r = s.spu(j, x[0x78 // 4], x[0x7c // 4], a); j.res = struct.unpack('>10Q', s.m.read(s.spustat, 80)); v = r.r3 & 0xffffffff
        finally: s.depth -= 1; s.nested -= 1; s.t, s.who = keep; s.m.regs = kr
        n = len(s.jobs); s.fetch(); d = j.res[0] * getattr(s, 'scale', {}).get(s.name(j), 1) + s.extra + s.over + x[0x7c // 4] / 8.
        for k in s.jobs[n:]: k.at = T + d
        if d > 100 * MS: print('strange', s.name(j), j.nr, j.res, s.extra, T, d)
        s.seq += 1; heapq.heappush(s.fin, (T + d, s.seq, j)); j.tries += 1
        if v: k = Job(); [setattr(k, q, getattr(j, q)) for q in Job.__slots__]; k.at = T + d; s.counts(k, 1, 0); s.jobs.append(k); s.lines.append((s.name(j) + ' refused', j.at, T, T + d)); return d
        s.done.append(j); s.lines.append((s.name(j), j.at, T, T + d)); return d
    def runppe(s, j, who):
        """on the clock s.t of the thread that runs it"""
        m = s.m; s.counts(j, -1, 1); a = JOBAT + 0x80 * (8 + s.depth); m.write(a, j.b); s.depth += 1; f = m.r32(j.mod + 8); keep = m.regs.copy(); w = s.who; s.who = who; t0 = s.t
        try: t = m.regs.r[13] & 0xffffffff; old = m.r32(t - 0x7000); m.w32(t - 0x7000, a); r = m.call(m.r32(f), a, regs={'r2': m.r32(f + 4)}); m.w32(t - 0x7000, old); v = r.r3 & 0xffffffff; j.res = (r.n,)
        finally: s.depth -= 1; s.who = w
        m.regs = keep; s.counts(j, 0, -1); j.tries += 1; s.t += 3200 * 3
        if v: s.counts(j, 1, 0); j.nr = s.nr; s.nr += 1; s.jobs.append(j); return False                    # back to the end of the queue
        s.done.append(j); s.lines.append((s.name(j) + '@' + who, j.at or 0, t0, s.t)); return True
    def sync(s, T):
        if s.nested: return
        while 1:
            Q = sorted((j for j in s.jobs if s.isspe(j) and s.name(j) not in s.skip), key=s.rank); best = None
            i = min(range(len(s.spe)), key=lambda i: s.spe[i]); f = s.spe[i]
            if Q:
                t = max(f, min(j.at or 0 for j in Q)); j = next(j for j in Q if (j.at or 0) <= t); best = t
            if s.hspeed and s.who == 'main':
                P = [j for j in s.jobs if not s.isspe(j) and s.name(j) not in s.skip and s.can(j) and getattr(s, 'hskip', {}).get(j.nr, 0) <= s.hfree]
                if P:
                    h = min(P, key=lambda j: (max(s.hfree, j.at or 0), j.nr)); th = max(s.hfree, h.at or 0)
                    if th <= T and (best is None or th <= best):
                        s.finish(th); keep = s.t; s.t = th; s.jobs.remove(h); ok = s.runppe(h, 'helper'); d = (s.t - th) * s.hspeed; s.hfree = th + max(d, 3200 * 65 if not ok else 0); s.t = keep; continue
            if best is None or best > T: break
            s.finish(best); s.jobs.remove(j); s.spe[i] = best + s.runspe(j, best)
        s.finish(T)
    def spu(s, j, prog, size, a):
        no = s.spudepth; s.spudepth += 1; r = s.m.call(SPUCALL, prog, size, a, s.worker, s.spustat, s.spurs, s.wid, no, check=False); t = 0
        if r.stop != 'ret': raise ppcrun.RunError('%s: job %s nr %d: %s' % (r.stop, s.name(j), j.nr, r.msg))
        while r.r3 & 0xffffffff == 0x59494c44:                                        # the job waits for jobs that it has issued itself
            n = len(s.jobs); s.fetch(); K = s.jobs[n:]; t += 1; assert t < 3000
            if not K: K = [k for k in s.jobs if s.isspe(k) and s.name(k).startswith('fx_draw_')]
            if not K:
                assert s.fin, 'SPE job waits for ever: ' + s.name(j); tt, _, k = heapq.heappop(s.fin); s.counts(k, 0, -1); s.extra = max(s.extra, tt - s.jobstart - struct.unpack('>Q', s.m.read(s.spustat, 8))[0]); r = s.m.call(SPUCALL, 0, 0, a, s.worker, s.spustat, s.spurs, s.wid, no); continue
            k = K[0]; s.jobs.remove(k); s.counts(k, -1, 1); x = struct.unpack('>32I', k.b); b = JOBAT + 0x80 * (8 + s.depth); s.m.write(b, k.b); s.depth += 1; stat = s.m.read(s.spustat, 80); s.spu(k, x[0x78 // 4], x[0x7c // 4], b); k.res = struct.unpack('>10Q', s.m.read(s.spustat, 80)); s.extra += k.res[0] / 2.; s.depth -= 1; s.counts(k, 0, -1); s.done.append(k); s.m.write(s.spustat, stat)
            r = s.m.call(SPUCALL, 0, 0, a, s.worker, s.spustat, s.spurs, s.wid, no)
        s.spudepth -= 1; return r
    def wait(s, m):
        c = (m.regs.r[3] & 0xffffffff) or s.m.r32(G) + 0x58; th = m.regs.r[4]; frm = m.regs.lr & 0xffffffff; t0 = s.t; asleep = 0.0; own = 0.0; idle = 0; wait_on = set(); up = 0
        for j in s.jobs:
            if j.at == 1e18: j.at = s.t
        s.sync(s.t)
        while s.pair(c) > th:
            idle += 1
            if idle > 4000: raise ppcrun.RunError('nested %d spe %s t %.3f waits for ever for %x (%s) pair %x th %x; left %s; last %s' % (s.nested, [round(x / MS, 3) for x in s.spe], s.t / MS, c, MODS.get(c - 0x18, '?'), s.pair(c), th, collections.Counter(s.name(j) for j in s.jobs), [(l[0], round((l[1] or 0) / MS, 3), round(l[2] / MS, 3)) for l in s.lines[-12:]]))
            P = [j for j in s.jobs if not s.isspe(j) and s.name(j) not in s.skip and s.can(j) and (j.at or 0) <= s.t and getattr(j, 'val', 0) is not None and s.retry.get(j.nr, 0) <= s.t]
            if P and s.who != 'helper':
                j = P[0]; s.jobs.remove(j); t = s.t; ok = s.runppe(j, s.who); own += s.t - t
                if not ok: s.retry[j.nr] = s.t + 65 * 3200
                s.sync(s.t); continue
            d = 65 * 3200.; asleep += d; s.t += d; s.sync(s.t)
        s.sl.append((frm, MODS.get(c - 0x18, '%x' % c), t0, s.t, asleep, own, s.who)); return 0
    retry = {}
def show(S, t0=None):
    a = [x for x in S.sl if x[3] - x[2] > 0.02 * MS]
    for f, n, x, y, z, o, w in a: print('  wait at %x %-6s for %-22s from %7.3f to %7.3f  %6.3f ms (asleep %.3f, own jobs %.3f)' % (f, w, n, (x - t0) / MS, (y - t0) / MS, (y - x) / MS, z / MS, o / MS))
if __name__ == '__main__':
    A = [x for x in sys.argv[1:] if '=' not in x]; O = dict(x.split('=') for x in sys.argv[1:] if '=' in x); S = Sched(A[0] if A else 'fire', T35 if O.get('elf') == 't35' else O.get('elf'), helper=float(O.get('helper', 0)), main=float(O.get('main', 1)), nspe=int(O.get('spe', 6))); S.retry = {}; marks = {}
    for a, n in ((0x43e7f0, 'fx_update'), (0x417d00, 'dpvs'), (0x43ea30, 'portalled'), (0x41d668, '41d668'), (0x3e93ec, '3e93ec'), (0x3e8480, '3e8480'), (0x27d0f0, '27d0f0'), (0x3e8240, '3e8240'), (0x3e8d08, '3e8d08'), (0x43b98c, '43b98c')): S.m.hook(a, py=lambda m, n=n: (marks.setdefault(n, S.t), 'original')[1])
    S.clock(); r = S.m.call(0x1e4de4, check=False); print(r.stop, S.m.where(r)[:80], 'end %.3f' % (S.t / MS)); t0 = marks['fx_update']; print({k: round((v - t0) / MS, 3) for k, v in marks.items()}, 'fx_update at', round(t0 / MS, 3)); show(S, t0)
    if 'lines' in O:
        for n, a, x, y in sorted(S.lines, key=lambda q: q[2]):
            if x >= t0 - 0.5 * MS and x < t0 + 12 * MS: print('    %-28s issued %7.3f  %7.3f .. %7.3f  %6.3f' % (n, ((a or 0) - t0) / MS, (x - t0) / MS, (y - t0) / MS, (y - x) / MS))
