"""pic.py: one picture of the main thread (1e4de4) in the interpreter, like lead/allpic.py, with the program zm_t35s.elf; nuge=1: the SPE jobs of the physics really run (plugin spu/nuge.so)"""
import sys, os, struct, time
os.environ.setdefault('PPCDEV', '@BO3@/src/ppc'); os.environ.setdefault('BUILD', 'bo3zmt34m'); os.environ.setdefault('OPENBLAS_NUM_THREADS', '1')
sys.path[:0] = ['@BO3@/src', '@BO3@/build/wf1/replay']
from run_sv import *; import real
H = '@BO3@/build/wf1/attack_cache/sim/'; ELF = '@BO3@/build/patch/zm_t35s.elf'; ORIG = '@BO3@/input/EBOOT.elf'
def pic(snap, elf=ELF, dt=20, clean=1, nuge=1, strict=1, ms=25):
    real.SNAP = '@BO3@/logs/snap/' + snap; m = mainthread(elf, ms=ms); m.seen2 = []; quiet(m, m.seen2); m.write(0x1238f8c, b'\0'); m.skipjobs(); m.hook(0x5d7610, ret=1); m.option('tbstep', 0); m.hook(0xd4a2c8, stop=True); m.hook(0x9653f4, ret=0)
    if dt: x = m.r32(0xe04b90) + 0x2f4c; m.w32(x, m.r32(x) + dt)
    if clean: m.option('cleanstack', 1)
    if strict: m.option('strict', 1)
    if nuge: m.post('L', ppcrun.lin(H + 'spu/nuge.so').encode() + b'\0'); m.hook(0x59347c, c='nuge_job', log=False)
    m.keep(); return m
def go(m, limit=10 ** 8): return m.call(0x1e4de4, limit=limit, check=False)
def mem(m): return {a + i: b[i] for a, o, b in m.changed() for i in range(len(b))}
def diff(a, A, b, B, lo=0x2c96540, hi=0x2ca0000):
    d = sorted(x for x in set(A) | set(B) if not lo <= x < hi and (A[x] if x in A else a.read(x, 1)[0]) != (B[x] if x in B else b.read(x, 1)[0])); g = []
    for x in d:
        if g and x - g[-1][1] <= 8: g[-1][1] = x
        else: g.append([x, x])
    return len(d), ['%x+%x' % (u, v - u + 1) for u, v in g]
if __name__ == '__main__':
    for s in sys.argv[1:] or ['r20c', 'fire']:
        for n in (0, 1):
            t = time.time(); m = pic(s, nuge=n); r = go(m); print(s, 'physics jobs', n, r.n, 'instructions', m.where(r)[:100], '%.1f s' % (time.time() - t), flush=True)
            if n: print(open(H + 'nuge.log').read())
            m.close()
