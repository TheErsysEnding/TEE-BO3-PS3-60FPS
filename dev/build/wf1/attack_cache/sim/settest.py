"""settest.py snap mode seeds yd: the list of constant sets starts empty (count 1) as in the real game, old records in another order; after the picture: does every number that came back stand for the wanted set?
mode 0 = original program, 1 = memory of lines (cur/), 2 = like 1, but the two places 1a204 1a22c as in the original"""
import sys, struct, collections, time; from partest import *
s, mode, seeds, yd = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]); par_n = int(sys.argv[5]) if len(sys.argv) > 5 else 5; same = 'same' in sys.argv
open(C_ + 'setlog', 'w').write(str(1 * ('flip' not in sys.argv and 'gap' not in sys.argv) + 2 * ('flip' in sys.argv) + 4 * ('gap' in sys.argv) + 8 * ('many' in sys.argv)))
OV0 = open(C_ + 'ov.bin', 'rb').read()
def patch(on):
    o = bytearray(OV0)
    if on:
        for a in (0x1a204, 0x1a22c, 0x1a1a4): o[a:a + 4] = b'\0\0\0\0'
    open(C_ + 'ov.bin', 'wb').write(o)
def match(want, rec):
    k = want[119]
    if k & rec[119] != k: return False
    for i in range(7):
        if k >> i & 1 and (want[112 + i] != rec[112 + i] or want[16 * i:16 * i + 16] != rec[16 * i:16 * i + 16]): return False
    return True
tot = collections.Counter()
patch(mode == 2)
try:
    for seed in range(1, seeds + 1):
        open(C_ + 'run.cfg', 'w', newline='\n').write('ov %d reload 0 log 0 par %d seed %d yd %d break 0\n' % (1 if mode else 0, par_n, seed, yd)); open(H + 'fig.log', 'w').close()
        m = pic(s, nuge=0); m.post('L', ppcrun.lin(H + 'spu/nuge2.so').encode() + b'\0'); m.hook(0x59347c, c='nuge_job', log=False); m.hook(0xd20100, c='fig_job', log=False); m.hook(0x61e640, c='fig_wait', log=False); m.hook(0x192ec, c='fig_wait', log=False)
        for a in TICK: m.hook(a, c='fig_tick', log=False)
        m.write(EXT, open(C_ + 'ext.bin', 'rb').read())
        b = m.r32(0x2552200 + 0x168) + 0xcb220; n = m.r32(b - 4); R = [m.read(b + 120 * i, 120) for i in range(n)]
        rnd = __import__('random').Random(seed); order = [0] + rnd.sample([1, 2, 3, 4, 5], 5) if not same else list(range(6))
        for i in range(1, n): m.write(b + 120 * i, R[order[i]] if i < 6 else R[i])
        if 'many' in sys.argv:                       # old records = sets of the same kind in any order, as they stand there from two pictures ago
            K = [r for r in R[1:6] if r[112] in (0xb8, 0xba)]
            for i in range(1, 16): r = bytearray(rnd.choice(K)); r[4:8] = struct.pack('>f', rnd.choice([1.0, 1.0, 0.5, 0.25])); m.write(b + 120 * i, bytes(r))
        m.w32(b - 4, 1); m.keep(); r = go(m); w = m.where(r)[:60]
        N = m.r32(b - 4); L = [l.split() for l in open(H + 'set.log')]; bad = []; idx = collections.Counter(); per = collections.Counter()
        for q in L:
            i = int(q[0]); want = bytes.fromhex(q[1]); idx[i] += 1; per[q[2]] += 1
            if not match(want, m.read(b + 120 * i, 120)): bad.append((i, want[112:120].hex(), want[:16].hex(), m.read(b + 120 * i, 120)[112:120].hex(), m.read(b + 120 * i, 16).hex()))
        l = open(H + 'fig.log').read(); J, a = table(l); st = sum(sum(j[7:13]) for j in J)
        tot['pictures'] += 1; tot['searches'] += len(L); tot['wrong'] += len(bad); tot['pictures with wrong'] += bool(bad); tot['stale'] += st; tot['records'] += N; m.close()
        if bad or seed % 5 == 0 or seed == 1: print(s, 'mode', mode, 'seed', seed, 'records', N, 'searches', len(L), 'per job', sorted(per.values(), reverse=True), dict(idx), 'wrong', len(bad), bad[:2], 'stale', st, w[:30], flush=True)
finally: patch(False)
print('ALL', s, 'mode', mode, dict(tot))
