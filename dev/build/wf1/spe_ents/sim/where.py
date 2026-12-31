"""where.py snap jobname nr: reads of a job by region of main memory: region (64 KB pages joined), number, different lines, bytes, places; and all writes of the whole picture into these lines"""
import sys; sys.path.insert(0, '@BO3@/build/wf1/spe_ents/sim'); from sim import *
sn, JN, want = sys.argv[1], sys.argv[2], int(sys.argv[3]); S = Sim(sn, order='lazy', skip=['entity_offload_spu']); m = S.m; real = S.spu; st = [0]; LOG = D + 'sim/out/spulog.bin'
def rd(): L = open(LOG, 'rb').read(); return [struct.unpack_from('<8I', L, i) for i in range(0, len(L), 32)]
W = collections.defaultdict(set); G = []; own = []
def spu(j, prog, size, a):
    m.call(SPUOPT, 1); r = real(j, prog, size, a); m.call(SPUOPT, 2); L = rd(); n = S.name(j); me = 0
    if n == JN: st[0] += 1; me = st[0] - 1 == want
    if me: G.extend(L)
    for x in L:
        if x[0] in (1, 3):
            for q in range(x[2] & ~127, x[2] + x[1], 128): W[q].add('OWN' if me else n)
    return r
S.spu = spu; m.keep() if 0 else None; S.picture(); S.m.close()
R = collections.OrderedDict()
for x in sorted((x for x in G if x[0] in (0, 2)), key=lambda x: x[2]):
    k = x[2] >> 14; R.setdefault(k, []).append(x)
out = []; last = None
for k, L in R.items():
    if last is not None and k - last <= 1: out[-1] += L
    else: out.append(list(L))
    last = k
print(sn, JN, 'reads', sum(len(o) for o in out))
for o in sorted(out, key=lambda o: -len(o)):
    ln = {q for x in o for q in range(x[2] & ~127, x[2] + x[1], 128)}; w = collections.Counter(n for q in ln for n in W.get(q, ())); P = collections.Counter('%x' % x[4] if x[4] < 0x40000 else '?' for x in o)
    print('%8x..%8x reads %5d lines %4d bytes %6d atomics %d | places %s | lines written by %s' % (o[0][2], max(x[2] + x[1] for x in o), len(o), len(ln), sum(x[1] for x in o), sum(x[0] == 2 for x in o), ' '.join('%s*%d' % q for q in P.most_common(7)), dict(w)))
