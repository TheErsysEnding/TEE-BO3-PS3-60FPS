"""allpic.py config.json snap [main|server|both] [set ...]: whole picture of the main thread (1e4de4 to its end; jobs are thrown away: 9653f4 answers 0) and whole server frame (328340) out of a snapshot, old program against the new parts of a config of partlive.py (switch sets, default 1).
The memory at the end must be the same, except the work memory of the parts (2c96540..2ca0000). Prints the instructions and, with cost=1, the cycles of the model."""
import sys, os, json, time; os.environ.setdefault('BUILD', 'bo3zm19s'); os.environ.setdefault('PPCDEV', '@BO3@/src/ppc'); A = [x for x in sys.argv[1:] if '=' not in x]; O = dict(x.split('=') for x in sys.argv[1:] if '=' in x); sys.path[:0] = ['@BO3@/src', '@BO3@/build/wf1/replay']; sys.argv = ['x', A[0]]
import partlive as PL; sys.argv = ['x']; from run_sv import *; import real; real.SNAP = '@BO3@/logs/snap/' + A[1]; WHO = A[2] if len(A) > 2 else 'both'; SETS = A[3:] or ['1']
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()): B, V, info = PL.make(json.load(open(A[0])))
LO, HI = 0x2c96540, 0x2ca0000; DT = int(O.get('dt', '20')); FULL = O.get('full', '1') == '1'; CLEAN = O.get('clean', '0') == '1'      # full=0: stop at 41046c as before 19:22; clean=1: left over stack content is zero in both programs
def machine1(who, k):
    if who == 'main': m = mainthread(ms=25); seen = []; quiet(m, seen); m.write(0x1238f8c, b'\0'); m.skipjobs(); m.hook(0x5d7610, ret=1); m.option('tbstep', 0); m.hook(0xd4a2c8, stop=True); m.hook(0x9653f4, ret=0) if FULL else m.hook(0x41046c, stop=True)
    else: m = server(); seen = []; quiet(m, seen); m.option('tbstep', 0)
    if k != '0':
        for a, b in B: m.write(a, b)
        for a, w in V[k]: m.w32(a, w)
    if who == 'main' and DT: x = m.r32(0xe04b90) + 0x2f4c; m.w32(x, m.r32(x) + DT)      # the picture is DT ms long (without this the time of the client stands still and much work is skipped)
    if CLEAN: m.option('cleanstack', 1)
    m.option('strict', 1)                                                 # an address above 32 bits stops the PS3: stop here too
    m.keep(); m.seen2 = seen; return m
def run(m, who, limit=10 ** 8):
    return m.call(0x1e4de4, limit=limit, check=False) if who == 'main' else m.call(0x328340, m.r32(0x1744a00 + 2412) + 50, limit=limit, check=False)
def mem(m): return {a + i: b[i] for a, o, b in m.changed() for i in range(len(b)) if not LO <= a + i < HI}
bad = 0
for who in (('main', 'server') if WHO == 'both' else (WHO,)):
    a = machine1(who, '0'); t = time.time(); ra = run(a, who); M = mem(a); print('%s %s old: %d instructions, end %s' % (A[1], who, ra.n, a.where(ra)[:90]), '%d bytes changed, %.1f s' % (len(M), time.time() - t), flush=True)
    for k in SETS:
        b = machine1(who, k); t = time.time(); rb = run(b, who); N = mem(b); d = sorted(x for x in set(M) | set(N) if (M[x] if x in M else a.read(x, 1)[0]) != (N[x] if x in N else b.read(x, 1)[0])); g = []
        for x in d:
            if g and x - g[-1][1] <= 8: g[-1][1] = x
            else: g.append([x, x])
        nz = lambda q: [(x[0], ['stack' if '0xd00' in v[:5] or '0xd01' in v[:5] else v for v in x[1]]) for x in q]      # addresses on the stack depend on who runs a job
        same = nz(a.seen2) == nz(b.seen2); bad += bool(d) or not same
        print('   set %s: %d instructions (%+.1f %%), end %s, %d bytes changed, %d DIFFERENT %s, calls to the system %s, %.1f s' % (k, rb.n, 100 * (rb.n / ra.n - 1), b.where(rb)[:60], len(N), len(d), ['%x+%x' % (u, v - u + 1) for u, v in g][:14], 'same' if same else 'NOT THE SAME (%d, %d)' % (len(a.seen2), len(b.seen2)), time.time() - t), flush=True); b.close()
    a.close()
sys.exit(bad > 0)
