"""draw.py snap [elf=t35|orig] [only=name,..]: a whole picture, then the drawing jobs that are left at its end (they run while the next picture is built) and the shader patch jobs that the drawing thread makes out of their queue: time, transfers"""
import sys; sys.path.insert(0, '@BO3@/build/wf1/spe_draw/sim'); from sim import *
DR = ('r_draw_depth', 'r_draw_lit', 'r_draw_lit_bsp', 'r_draw_lit_static_model', 'r_shaderpatch_ps3')
LFQ = 0x1c24e80                                                                           # two queues of 880 bytes, one per eye: entries of 16 bytes, one per piece of the list for r_shaderpatch_ps3
class DSim(Sim):
    def h(s, a): return struct.unpack('>H', s.m.read(a, 2))[0]
    def __init__(s, snap='fire', elf=T35, **k):
        k.setdefault('order', 'lazy'); k.setdefault('skip', []); super().__init__(snap, elf, **k); m = s.m
        for q in (0, 1): a = LFQ + q * 0x880; m.write(a, m.read(a + 8, 2))                     # nothing of the picture before is left in the queues
        m.w32(0x40300f30, 0xffffff)                                                       # label that the chip writes at the end of a picture: the patch jobs wait for it (their ring in the chip's memory is free then)
        m.hook(0xa3b674, py=s.lfsize); m.hook(0xa3b714, py=s.lfpop)
    def lfsize(s, m): q = m.regs.r[3] & 0xffffffff; m.w32(m.regs.r[4] & 0xffffffff, (s.h(q + 8) - s.h(q)) & 255); return 0
    def lfpop(s, m):
        q = m.regs.r[3] & 0xffffffff; a, b = s.h(q), s.h(q + 8)
        if a == b: return 0x80410114
        m.write(m.regs.r[4] & 0xffffffff, m.read(q + 128 + 16 * (a & 127), 16)); m.write(q, struct.pack('>H', a + 1 & 255)); return 0
    def patchjobs(s):
        for q in (0, 1): s.m.call(0x421594, q)
    def rest(s, cb=None, limit=600):
        n = 0
        while n < limit:
            j = next((j for j in s.jobs if s.name(j) in DR and s.can(j)), None)
            if j is None:
                k = len(s.jobs); s.patchjobs()
                if len(s.jobs) == k: break
                continue
            s.jobs.remove(j); ok = s.run(j); n += 1
            if cb: cb(j, ok)
        return n
if __name__ == '__main__':
    A = [x for x in sys.argv[1:] if '=' not in x]; O = dict(x.split('=', 1) for x in sys.argv[1:] if '=' in x)
    S = DSim(A[0] if A else 'fire', None if O.get('elf') == 'orig' else O.get('elf', T35)); r = S.picture(); print(r.stop, S.m.where(r)[:100])
    def cb(j, ok): x = struct.unpack('>32I', j.b); print('%-24s nr %4d q %-8s %7.3f ms instr %8d wait %6.3f gets %5d puts %5d atom %5d in %7d out %7d %s | %s | %s' % (S.name(j), j.nr, QN.get(j.q, '?'), j.res[0] / 3.2e6, j.res[1], j.res[2] / 3.2e6, *j.res[3:8], '' if ok else 'AGAIN', ' '.join('%x' % v for v in x[4:8]), ' '.join('%x' % v for v in x[12:20])))
    try: print(S.rest(cb), 'jobs')
    except ppcrun.RunError as e: print('ERROR', str(e)[:3000])
    print('left', collections.Counter(S.name(j) for j in S.jobs)); C = {}
    for j in S.done:
        if S.name(j) in DR: q = C.setdefault(S.name(j), [0] * 7); q[0] += 1; q[1] += j.res[0]; q[2] += j.res[2]; q[3] += j.res[3]; q[4] += j.res[4]; q[5] += j.res[5]; q[6] += j.res[1]
    for n, q in C.items(): print('%-24s jobs %2d  %7.3f ms, waiting %6.3f, gets %5d puts %5d atomics %4d instr %d' % (n, q[0], q[1] / 3.2e6, q[2] / 3.2e6, *q[3:]))
