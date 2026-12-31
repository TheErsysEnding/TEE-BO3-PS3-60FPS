"""seq.py snap jobname image.bin nr: the sequence of the puts / atomics of the old and the new program, first difference"""
import sys; sys.path.insert(0, '@BO3@/build/wf1/spe_ents/sim'); from sim import *
sn, JN, img, want = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]); S = Sim(sn, order='lazy', skip=['entity_offload_spu']); m = S.m; real = S.spu; b = open(img, 'rb').read(); m.map(0x41200000, 0x100000); m.write(0x41200000, b); st = [0]
def rd():
    L = open(D + 'sim/out/spulog.bin', 'rb').read(); return [struct.unpack_from('<8I', L, i) for i in range(0, len(L), 32)]
def spu(j, prog, size, a):
    if S.name(j) != JN: return real(j, prog, size, a)
    st[0] += 1
    if st[0] - 1 != want: return real(j, prog, size, a)
    m.keep(); m.call(SPUOPT, 1); real(j, prog, size, a); m.call(SPUOPT, 2); A = rd(); m.reset(); m.w32(S.spustat, *[0] * 20); m.call(SPUOPT, 1); real(j, 0x41200000, len(b), a); m.call(SPUOPT, 2); B = rd(); raise SystemExit((A, B))
S.spu = spu
try: S.picture()
except SystemExit as e: A, B = e.code
f = lambda R: [(x[0], x[1], x[2], x[3], x[4]) for x in R if x[0] in (1, 2, 3) and not (x[0] == 1 and x[1] == 1)]; a, c = f(A), f(B); print(len(a), len(c))
for i, (x, y) in enumerate(zip(a, c)):
    if x[:3] != y[:3]:
        for k in range(max(0, i - 4), i + 4): print(k, 'old %d %d %x at %x from %x' % a[k], '| new %d %d %x at %x from %x' % c[k])
        break
else: print('same sequence')
g = lambda R: [(x[2], x[3]) if x[1] == 1 else (x[2], x[3], 'flush') for x in R if (x[0] == 1 and x[1] == 1) or (x[0] == 0 and x[1] == 4 and x[4] == 0x4944)]; p, q = g(A), g(B); print(len(p), len(q))
for i, (x, y) in enumerate(zip(p, q)):
    if x[0] != y[0]: print(i, ["%x %x" % z[:2] for z in p[max(0, i - 6):i + 8]], ["%x %x" % z[:2] for z in q[max(0, i - 6):i + 8]]); break

S.m.close()
