"""order2.py snap fn ...: which parts of the picture (called later or earlier in 16dee0) could run in the middle of the physics 6753ac without any change of the memory at the end of the picture?"""
import sys; sys.path.insert(0, '@BO3@/build/wf1/replay'); from run_sv import *
import real; real.SNAP = '@BO3@/logs/snap/' + sys.argv[1]; F = [int(x, 16) for x in sys.argv[2:]]
def new(ms=25): m = mainthread(ms=ms); seen = []; quiet(m, seen); m.write(0x1238f8c, b'\0'); m.skipjobs(); m.hook(0x5d7610, ret=1); m.option('tbstep', 0); return m
def go(m): return m.call(0x1e4de4, limit=2 * 10 ** 8, check=False)
def mem(A): return {a + i: b[i] for a, o, b in A for i in range(len(b))}
# first run: arguments and callers of every candidate
a = new(); P = {}; K = []
def note(f):
    def h(mm):
        lr = mm.regs.lr & 0xffffffff; K.append((f, lr)); P.setdefault(f, []).append((mm.regs.copy(), lr)); return 'original'
    return h
for f in F: a.hook(f, py=note(f))
ra = go(a); A = mem(a.changed()); print('normal', a.where(ra)[:100], {('%x' % f): [(hex(l), '%x' % (a.fn(l)), hex(R.r[3] & 0xffffffff), hex(R.r[4] & 0xffffffff)) for R, l in v][:3] for f, v in P.items()})
for f in F:
    if f not in P: print('%x never called' % f); continue
    R0, lr0 = P[f][0]; b = new(); st = {}
    def early(mm):
        if not st.get('x'):
            st['x'] = 1; R = mm.regs.copy(); q = mm.call(f, *[x & 0xffffffff for x in R0.r[3:11]], f=[R0.fl(i) for i in range(1, 9)], check=False); st['r'] = q.stop + ' ' + str(q.n); st['ret'] = q.regs.r[3]; mm.regs = R
        return 'original'
    def late(mm):
        if (mm.regs.lr & 0xffffffff) == lr0 and st.get('r'): st['skipped'] = 1; return st['ret']
        if (mm.regs.lr & 0xffffffff) == lr0 and not st.get('x'): st['skipped'] = 'before'; return 0
        return 'original'
    b.hook(0x6753ac, py=early); b.hook(f, py=late); rb = go(b); B = mem(b.changed()); d = sorted(x for x in set(A) | set(B) if (A[x] if x in A else a.read(x, 1)[0]) != (B[x] if x in B else b.read(x, 1)[0])); g = []
    for x in d:
        if g and x - g[-1][1] <= 8: g[-1][1] = x
        else: g.append([x, x])
    print('%x' % f, st, b.where(rb)[:60], 'different bytes', len(d), [('%x+%x' % (u, v - u + 1)) for u, v in g][:12], flush=True); b.close()
a.close()
