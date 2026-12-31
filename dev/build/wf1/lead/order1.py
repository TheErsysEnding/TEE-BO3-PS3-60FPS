"""order1.py: one picture of the main thread: original order against 'animation time 16b87c in the middle of the physics 6753ac' and 'texture round 418dec there too': is the memory the same afterwards?  Also: which memory do both parts read and write"""
import sys; sys.path.insert(0, '@BO3@/build/wf1/replay'); from run_sv import *
SNAPN = sys.argv[1] if len(sys.argv) > 1 else 'r20c'
import real; real.SNAP = '@BO3@/logs/snap/' + SNAPN
def run(mode, stop=0x96d90, ms=25):
    m = mainthread(ms=ms); seen = []; quiet(m, seen); m.write(0x1238f8c, b'\0'); m.skipjobs(); m.hook(0x5d7610, ret=1); m.option('tbstep', 0); st = {'n': 0}
    if stop: m.hook(stop, stop=True)
    if mode:
        def early(mm):
            if not st['n']:
                st['n'] = 1; R = mm.regs.copy()
                for f in mode: q = mm.call(f, *((0, 0, 0) if f == 0x418dec else (0,)), check=False); st[f] = q.stop + ' ' + str(q.n)
                mm.regs = R
            return 'original'
        m.hook(0x6753ac, py=early)
        for f in mode: m.hook(f, py=lambda mm, f=f: 0 if st.get(f) else 'original')
    r = m.call(0x1e4de4, limit=2 * 10 ** 8, check=False); return m, r, st, seen
def mem(A): return {a + i: b[i] for a, o, b in A for i in range(len(b))}
def cmp(mode, stop):
    a, ra, _, _ = run((), stop); A = mem(a.changed()); b, rb, st, _ = run(mode, stop); B = mem(b.changed()); d = sorted(x for x in set(A) | set(B) if A.get(x, a.read(x, 1)[0] if x not in A else None) != B.get(x, b.read(x, 1)[0] if x not in B else None))
    print([hex(x) for x in mode], 'stop %x' % (stop or 0), a.where(ra)[:90], '|', b.where(rb)[:90], st, len(A), len(B), 'different bytes', len(d)); g = []
    for x in d:
        if g and x - g[-1][1] <= 8: g[-1][1] = x
        else: g.append([x, x])
    print('   ', [('%x+%x' % (u, v - u + 1)) for u, v in g][:40]); a.close(); b.close()
if __name__ == '__main__':
    for stop in (0x96d90, 0): cmp((), stop); cmp((0x16b87c,), stop); 
