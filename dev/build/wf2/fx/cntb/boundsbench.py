"""boundsbench.py [rounds] [scene] [clock]: does the depth bounds test of the chip (registers 380 on, 384 lowest, 388 highest stored depth; the game never uses it) refuse pixels BEFORE their program is calculated, in blocks of which size, and what does it cost?
   (boundsbench.py list = the tests, check = offline against the recording, sim = counts of the simulator)
Uses mem/earlybench.py (same rules: pause menu, own command list in free main memory, nothing of the game is changed, the game clears colour and depth afterwards). About 25 seconds.
Every test: a far layer (stored depth 0.3), a chess board with squares of n x n pixels at 0.6, then ONE full area with 24 instructions at 0.9 (the normal depth test lets every pixel through) is timed."""
import sys; sys.path.insert(0, '@BO3@/build/wf2/mem'); A = sys.argv[1:]; sys.argv = ['x']
import earlybench as E; from cmdbench import fl
O = '@BO3@/build/wf2/fx/cntb/'; E.T[:] = []; pre0, place0 = E.pre, E.place; HALF = 344064 / E.FULL
def t(name, db=None, **k): E.test(name, func=None, **k); E.T[-1].update(db=db)
N = 'no bounds test'; t(N, want=1); t('bounds 0 to 1, every pixel passes', (0., 1.), want=1, ref=N); t('no pixel passes', (.95, 1.), want=0, ref=N); t('bounds registers written, test off', (.95, 1., 0), want=1, ref=N)
for n in E.SIZES: t('far half passes, squares %d' % n, (0., .45), pat='chess', n=n, depth=1, want=.5 if n < 64 else HALF, ref=N)
for n in (4, 8, 16, 32): t('near half passes, squares %d' % n, (.45, 1.), pat='chess', n=n, depth=1, want=.5, ref=N)
t('everything lies far, near half asked (the case under fire)', (.45, 1.), want=0, ref=N); t('one instruction, no bounds test', timed='one', want=1, ref=N); t('one instruction, no pixel passes', (.95, 1.), timed='one', want=0, ref=N)
def pre(q, x):
    pre0(q, x); q.m(0xa6c, 0x206); z = .9; s = 1 / 16384; q.m(0x1efc, 256, *[fl(v) for v in (s, s, z * s, s)])
    if x['db']: q.m(0x384, fl(x['db'][0]), fl(x['db'][1])); q.m(0x380, 1 if len(x['db']) == 2 else 0)
E.pre = pre
E.B.RESTORE = E.B.RESTORE + [(0x380, (0,)), (0x384, (0, 0x3f800000))]        # the values the game starts with
if A and A[0] == 'list':
    for x in E.T: print(x)
    print(len(E.T), 'tests,', 4 * len(E.build()), 'bytes of commands')
elif A and A[0] == 'check': import cmdcheck; E.install(); cmdcheck.check(E.B)
elif A and A[0] == 'sim':
    import subprocess, struct; D = O + 'b/'; import os; os.makedirs(D, exist_ok=True); E.FPSIM[0] = 0x39250000; w = E.build(part=E.T, first=2)
    for n, b in (('l', struct.pack('>%dI' % len(w), *w)), ('v', E.S.VD), ('i', E.S.ID), ('f', E.FPB)): open(D + n + '.bin', 'wb').write(b)
    r = subprocess.run(['wsl', '-e', 'sh', '-c', 'cd @BO3_WSL@/build/wf2/fx/cntb/b && /tmp/fxcntb ../../../../../logs/snap/frame2/frame.cmd -t 2 -mem %x=l.bin -mem %x=v.bin -mem %x=i.bin -mem %x=f.bin -start 0x%x -stat t | tail -5' % (E.LIST, E.VTX, E.IDX, E.FPSIM[0], E.LIST)], capture_output=True, text=True, stdin=subprocess.DEVNULL); print(r.stdout[-200:], r.stderr[-300:])
    R = [l.split() for l in open(D + 't_draws.txt')]; I = {n: i for i, n in enumerate(R[0])}
    for k, x in enumerate(E.T): d = [d for d in R[1:] if int(d[I['step']]) == k + 2][:1]; v = sum(int(z[I['visible']]) for z in d); print('%-62s expected %7d visible %7d%s' % (x['name'], round(E.FULL * x['want']), v, '' if v == round(E.FULL * x['want']) else '  <-- other number'))
else:
    E.install(); from remote import send as send0; from ps3 import ftp; import ldfile, re, json; CNT = [[] for _ in E.T]; REP = [0]
    def send(f, c, *a):
        r = send0(f, c, *a); q = re.search(r'%08x:((?: [0-9a-f]{8})+)' % (REP[0] + 16 * E.STAMP), r) if REP[0] and c.startswith('wait 130; r32') else None; g = re.search(r'base (\d+) reports ([0-9a-f]+)', r); REP[0] = int(g[2], 16) if g else REP[0]
        if q:
            v = [int(z, 16) for z in q[1].split()]
            for k in range(len(E.T)): CNT[k].append(v[8 * k + 6])
        return r
    f = ftp()
    try: res = E.B.run(send, f, ldfile.load, int(A[0]) if A else 10, int(A[1]) if len(A) > 1 else 0, 'force' in A)
    finally: f.quit()
    clock = float(A[2]) if len(A) > 2 else 500; E.rows(res, CNT, clock); json.dump({x['name']: [v, c] for x, v, c in zip(E.T, res, CNT)}, open(O + 'boundsbench_%d.json' % clock, 'w', newline='\n'), indent=0)
