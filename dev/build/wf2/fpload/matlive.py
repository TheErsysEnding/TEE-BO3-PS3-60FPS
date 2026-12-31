"""matlive.py: the finished numbers of the materials with both new versions of the pixel programs in the RUNNING game (test and measurement; c/mat.c, x/numA.pkl, x/numB.pkl).
  matlive.py load        writes programs, function and tables into free ends of asset pools and the code room d46000 (looks first whether everything is free and the game has the expected templates), switch 0
  matlive.py on v        0 = the game's own programs, 1 = version A for every material (finished numbers, back faces known: 9 to 14 instructions less), 2 = version B for materials with a gloss picture of one colour (own technique sets), 3 = both
  matlive.py bild        game paused or frozen: pictures old / A / old / A+B / old compared pixel by pixel
  matlive.py zahl        counters: materials looked at, with version B now, own technique sets, room full, ...
  matlive.py out         everything back as it was, the pools too: ALWAYS before leaving the map (the script 'alles' does it by itself)
  matlive.py alles [fire] frozen scene 0 (fire = under constant fire): load, times of the chip per step (6 rounds: old, A, B, A+B), pictures, out     (about 3 minutes, builds bo3zmt..s)
  matlive.py test        all of it on the PC: snapshot r20c and the PPE interpreter instead of the console
Switch for other measuring tools: mcall d46000 v"""
import sys, os, struct, pickle; os.environ.setdefault('OPENBLAS_NUM_THREADS', '1'); A = sys.argv[1:]; sys.argv = ['x']; W = '@BO3@/build/wf2/fpload/'; sys.path[:0] = [W, '@BO3@/src', '@BO3@/build/wf2/mem']
import numpy as np, fpx, cload; AT = 0xd46000; CODE = 0x1800; TRAP = 0x7fe00008; POOL, NP = 0x13afa40, 2674; ROOM = 0xa000; P32 = lambda *w: struct.pack('>%dI' % len(w), *w); STATE = W + 'x/matlive.pkl'
class Fake:
    """the snapshot in place of the console"""
    def __init__(s): sys.path.insert(0, '@BO3@/src/ppc'); import ppcrun; s.m = ppcrun.Machine(ppcrun.BASE, snap='@BO3@/logs/snap/r20c'); s.m.write(AT, P32(TRAP) * (CODE // 4)); s.m.keep(); s.d = b''; s.ret = 0
    def send(s, f, t, *a):
        o = ''
        for c in t.split(';'):
            q = c.split()
            if q[0] == 'mcall': r = s.m.call(int(q[1], 16), int(q[2], 16)); assert not r.abi, r.abi; s.ret = r.r3
            elif q[0] == 'r32': o += '%08x: ' % int(q[1], 16) + ' '.join('%08x' % v for v in np.atleast_1d(s.m.r32(int(q[1], 16), int(q[2], 16)))) + '\n'
            elif q[0] == 'snap': s.d = bytes(64) + b''.join(P32(int(x, 16), int(n, 16)) + s.m.read(int(x, 16), int(n, 16)) for x, n in zip(q[1::2], q[2::2]))
        return 'snap ok done ' + o
    def get(s, f, p): return s.d
    def load(s, f, B, secs=0): [s.m.write(a, b) for a, b in B]; return '%d blocks' % len(B)
    def quit(s): pass
def console(fake=None):
    if fake: fpx.f = None; fpx.send, fpx.get, fpx.T, fpx.ldfile = fake.send, fake.get, '', fake
    else: fpx.console()
PAUSE = [.9]                                                # the owner's rule: never ask the console quickly several times in a row
def snap(R): import time; time.sleep(PAUSE[0]); return fpx.snap(R)
def total(h): return (h >> 16) + 17 if h >> 15 & 1 else 4 * (h >> 16) + 20
def load():
    FA, FB = (pickle.load(open(W + 'x/num%s.pkl' % k, 'rb')) for k in 'AB'); p, c = snap([(POOL, 16 * NP), (AT, CODE)]); assert set(struct.unpack('>%dI' % (CODE // 4), c)) == {TRAP}, 'the code room %x is not free' % AT
    E = {x[1]: struct.unpack_from('>4I', p, x[1] - POOL) for x in FA}; K = sorted(E); ok = set()
    for i in range(0, len(K), 40):
        for k, b in zip(K[i:i + 40], snap([(E[k][1], total(E[k][3]) + 3 & ~3) for k in K[i:i + 40]])):
            if b[:total(E[k][3])] == bytes(next(x[2] for x in FA if x[1] == k)): ok.add(k)
    print(len(ok), 'of', len(K), 'programs are the expected ones'); assert len(ok) > .9 * len(K), 'other map or other version'
    R = fpx.rooms(snap); free = [[a + 31 & ~31, e] for a, e, _ in R]; print('free ends of the pools:', ' '.join('%x..%x' % r[:2] for r in R)); data = []; big = max(free, key=lambda q: q[1] - q[0]); room = big[0]; big[0] += ROOM; assert big[0] <= big[1]
    def put(b):
        n = len(b) + 31 & ~15
        for q in free:
            if q[0] + n <= q[1]: a = q[0]; q[0] += n; data.append((a, bytes(b) + bytes(-len(b) % 4))); return a
        assert 0, 'no room'
    rows = [(x[1] + 4, E[x[1]][1], put(x[4])) for x in FA if x[4] and x[1] in ok]; V = []
    for nm, pool, old, pk, new, kind, unit in FB:
        if not new or pool not in ok: continue
        w = E[pool]; assert (w[3] & 127) + 1 == new[3]; V.append((pool, put(P32(w[0], put(new), 0, (len(new) - 17) << 16 | (w[3] & 0xff00) | new[3])), (0 if kind == 'map' else 1 if kind > .02 else 2) + (4 if unit is None else 0)))
    work = put(bytes(64)); tab = put(P32(*[y for v in V for y in v])); rt = put(P32(*[y for r in rows for y in r])); data = [d for d in data if d[0] != work] + [(work, P32(len(V), tab, room, room + ROOM, room, 0) + bytes(40))]
    cload.O = W + 'x/'; b, y = cload.build([W + 'c/mlive.c'], AT + 32, ('MATW=%d' % work, 'ROWS=%d' % rt, 'NROWS=%d' % len(rows)), 'mlive'); e = y['.sw']; code = P32(0x48000000 | (e - AT) & 0x3fffffc) + P32(TRAP) * 7 + b; assert len(code) <= CODE and '_start' not in y
    used = [(a, q[0], e_, s) for (a, e_, s), q in zip(R, free) if q[0] > a + 31]; B = snap([(a, e_ - a) for a, q, e_, s in used])
    for (a, q, e_, s), z in zip(used, B): assert (np.frombuffer(z, '>u4')[::s // 4] == fpx.order(a, e_, s, e_)).all(), 'the free end %x is not as expected (loaded already? then first: matlive.py out)' % a
    pickle.dump(dict(old=[(a, z[:(q - a + 3) & ~3]) for (a, q, e_, s), z in zip(used, B)], code=len(code), work=work, room=room, rows=rows, V=V), open(STATE, 'wb'))
    print(len(rows), 'versions A,', len(V), 'versions B,', sum(len(d) for _, d in data), 'bytes of data, code', len(code), 'bytes at %x, own technique sets at %x' % (AT, room)); print(fpx.ldfile.load(fpx.f, data + [(AT, code + bytes(-len(code) % 4))]).strip()[-90:])
def on(v): print(fpx.send(fpx.f, 'mcall %x %x; wait 500' % (AT, v), 20, 1.).strip()[-60:])
def zahl():
    J = pickle.load(open(STATE, 'rb')); r = fpx.send(fpx.f, 'r32 %x 10' % J['work'], 10, 1.); import re; w = [int(x, 16) for x in re.findall(r'\b[0-9a-f]{8}\b(?!:)', r)][:16]
    print('programs %d, own technique sets %x bytes, materials looked at %d, with version B %d, sets %d, room full %d, sets of two kinds %d, back faces kept %d, constant missing %d, %.2f ms' % (w[0], w[4] - w[2], *w[6:13], w[13] / 79800.)); return w
def out():
    J = pickle.load(open(STATE, 'rb')); on(0); fpx.send(fpx.f, 'wait 600', 10, 1.); print(fpx.ldfile.load(fpx.f, J['old'] + [(AT, P32(TRAP) * (J['code'] + 3 >> 2))]).strip()[-90:])
def bild():
    """pictures: old, A, old, A+B, old"""
    from zpic import shot; P = []; O = [0, 1, 0, 3, 0]; nm = {0: 'old', 1: 'A', 3: 'A+B'}
    try:
        for i, v in enumerate(O): on(v); P.append(shot(fpx.f, 'mat_%02d' % i))
        for i in range(len(P)):
            for j in (i + 1, i + 2):
                if j < len(P): d = np.abs(P[i] - P[j]).max(2); d[:250, :300] = 0; d[:140] = 0; d[670:] = 0; print('%-5s %-5s largest %3d, pixels >0: %6d, >1: %6d, >2: %6d, >8: %6d' % (nm[O[i]], nm[O[j]], d.max(), (d > 0).sum(), (d > 1).sum(), (d > 2).sum(), (d > 8).sum()), flush=True)
    finally: on(0)
def test():
    PAUSE[0] = 0; k = Fake(); console(k); m = k.m; load(); J = pickle.load(open(STATE, 'rb')); at = lambda: [m.r32(r[0]) for r in J['rows']]; ms = lambda: m.read(0x137da40, 40 * 5120); m0 = ms(); a0 = at(); assert a0 == [r[1] for r in J['rows']]
    def look(v):
        x = at(); y = ms(); ch = sum(y[40 * i + 24:40 * i + 28] != m0[40 * i + 24:40 * i + 28] for i in range(5120)); assert x == [r[2 if v & 1 else 1] for r in J['rows']] and (ch > 1000) == bool(v & 2) and (v & 2 or ch == 0) and all(y[40 * i:40 * i + 24] == m0[40 * i:40 * i + 24] and y[40 * i + 28:40 * i + 40] == m0[40 * i + 28:40 * i + 40] for i in range(5120)); return ch
    for v in (0, 1, 3, 2, 3, 1, 0, 3, 0): on(v); print('switch', v, 'materials with an own set', look(v)); w = zahl(); assert w[9:13] == [0, 0, 0, 0]
    import num; on(3); out(); ch = [(a, len(n)) for a, o, n in m.changed()]; look(0); C = [a for a, n in ch if a < 0x10000000]; print('after out:', len(ch), 'places other than before, all of them numbers of materials in the data of the map:', not C, [hex(a) for a in C[:5]]); assert not C
def main(c):
    if c[0] == 'test': return test()
    console()
    try:
        if c[0] == 'load': load(); on(0)
        elif c[0] == 'on': on(int(c[1]))
        elif c[0] in ('bild', 'zahl', 'out'): globals()[c[0]]()
        elif c[0] == 'alles':
            import subprocess, time; S = '@BO3@/src/'; call = lambda *a: subprocess.run([sys.executable, *a], cwd=S, check=True); load(); fpx.f.quit(); fpx.f = None; time.sleep(1)
            try:
                call(S + 'freeze.py', '0', *(['fire=4.5'] if 'fire' in c else [])); time.sleep(2); console(); on(3); zahl(); on(0); fpx.f.quit(); time.sleep(1)
                call('@BO3@/build/wf2/mem/stepts.py', '0', '6', 'alt=mcall %x 0' % AT, 'A=mcall %x 1' % AT, 'B=mcall %x 2' % AT, 'AB=mcall %x 3' % AT, 'now', 'stay'); time.sleep(2); console(); bild(); fpx.f.quit(); time.sleep(1)
            finally:
                try: console(); out(); fpx.f.quit(); fpx.f = None; time.sleep(1)
                finally: call(S + 'freeze.py', 'off')
    finally: fpx.f.quit() if getattr(fpx, 'f', None) else None
if __name__ == '__main__': assert A[:1] and A[0] in ('load', 'on', 'bild', 'zahl', 'out', 'alles', 'test'), __doc__; main(A)
