"""t_near.py [r20|fire ...]: the game's own function 416074 (adds the surfaces of one thing of the scene to the lists) in the interpreter, original against patched, with the scene of the snapshots:
all keys the same except the 6 bits of the sort key of the figures in list 2, these = class of the distance calculated here again; registers kept; switch 0 = as the game; made-up boxes, list kinds and keys for so_near alone.
Writes near/keys_<snapshot>_<mode>.json: the recorded list 2 with the new sort keys, sorted (for the jobs: near_jobs.py)"""
import sys, struct, json, random, collections; ARG = sys.argv[1:]; sys.dont_write_bytecode = True; sys.path[:0] = ['@BO3@/src/ppc']
import ppcrun, numpy as np
P = '@BO3@/build/wf2/sim/near/'; J = json.load(open(P + 'part.json')); AT = int(J['at'], 16); W = int(J['work'], 16); PL = J['parts']['near']['places']; code = open(P + 'near.bin', 'rb').read(); LIM = [4900.0, 14400.0, 57600.0]
np.seterr(all='ignore'); f32 = lambda x: float(np.float32(x))
def cls(lo, hi, eye):
    dx = f32(f32(lo[0] + hi[0]) - f32(eye[0] * 2)); dy = f32(f32(lo[1] + hi[1]) - f32(eye[1] * 2)); d = dy * dy + f32(dx * dx); return sum(1 for q in LIM if not d < q) if d == d else 3
tot = bad = 0
def ck(ok, *a):
    global tot, bad; tot += 1
    if not ok: bad += 1; print('WRONG', *a)
for sn in ARG or ('r20', 'fire'):
    g = {'__name__': 'k'}; sv = sys.argv; sys.argv = ['x', sn, '2']; exec(open('@BO3@/build/wf2/sim/cond/keys2.py').read().split('F=[(h>>26')[0], g); sys.argv = sv; K, V, r = g['K'], g['V'], g['r']; fb = {'r20': 0x1a8ac80, 'fire': 0x1997400}[sn]
    m = ppcrun.Machine(ppcrun.BASE, snap='@BO3@/logs/snap/' + sn)
    try: m.map(W & ~0xfff, 0x1000)
    except Exception as e: pass
    m.w32(0xe0be58, fb); eye = m.rf(fb + 0x85100, 3); print(sn, 'eye', eye, 'in the list record', struct.unpack('>3f', struct.pack('>3I', *[V.w(r + 16 + 4 * i) for i in range(3)])))
    m.write(AT, code); SC = 0x30100000; m.map(SC, 0x40000); POS, END, BUF, ST = SC, SC + 0x100, SC + 0x1000, SC + 0x30000
    for t in range(32): m.w32(POS + 4 * t, BUF + 0x1000 * t); m.w32(END + 4 * t, BUF + 0x1000 * t + 0xff0)
    m.keep()
    # things of the scene: records of 140 bytes whose first surface is in list 2
    S = {fb + 4 * (l & 0xffff) for h, l in K}; hit = []
    for a, l, o in V.REG:
        if a >= 0x4000000: continue
        x = np.frombuffer(V.mm[o:o + (l & ~3)].tobytes(), '>u4').astype(np.uint32); hit += [(a + 4 * int(i) - 108) for i in np.nonzero(np.isin(x, np.array(sorted(S), np.uint32)))[0]]
    rest = collections.Counter((e >> 20, e % 140) for e in hit).most_common(1)[0][0]; base = min(e for e in hit if (e >> 20, e % 140) == rest); E = []
    e = base - 140 * 60
    while e < base + 140 * 1500:
        s = m.r32(e + 108)
        if fb <= s < fb + 0x40000 and m.mapped(m.r32(e + 112), 4): E.append(e)
        e += 140
    print('things with surfaces of this picture', len(E))
    def run(e, mode, on):
        m.reset(); 
        for a, o, n in PL: m.w32(int(a, 16), (0x48000001 | (AT - int(a, 16)) & 0x3fffffc) if on else int(o, 16))
        m.w32(W, mode); m.w32(ST, 0xffffffff, 0, 0, 0); q = m.call(0x416074, e, 0, 5, POS, END, 0, 0, 1, 0, ST, 0, check=False); assert q.stop == 'ret' and not q.abi, (q.stop, q.msg, q.abi)
        k = []
        for t in range(32):
            p = m.r32(POS + 4 * t); n = (p - BUF - 0x1000 * t) // 8
            k += [(t,) + struct.unpack_from('>Q', m.read(BUF + 0x1000 * t, 8 * n), 8 * i) for i in range(n)]
        return k, q.n
    new = {1: {}, 2: {}}; kinds = collections.Counter(); ins = [0, 0]; cl = collections.Counter()
    for e in E:
        A, na = run(e, 2, 0); B, nb = run(e, 0, 1); ck(A == B, 'switch 0', '%x' % e); lo, hi = m.rf(e + 52, 3), m.rf(e + 64, 3); c = cls(lo, hi, eye)
        for mode in (1, 2):
            C, nc = run(e, mode, 1); want = [(t, (k & ~(63 << 58) | (c + (4 if mode == 1 else 0)) << 58) if t == 0 and k >> 58 == 4 and k >> 52 & 15 in (7, 8) else k) for t, k in A]; ck(C == want, '%x' % e, mode, c, [(t, '%x' % k) for t, k in C][:4], [(t, '%x' % k) for t, k in want][:4])
            for (t, k), (t2, k2) in zip(A, C):
                if t == 0: new[mode][k & 0xffff, k >> 32 & 0xfff] = k2 >> 58
        ins[0] += na; ins[1] += nc
        for t, k in A: kinds[t, k >> 58, k >> 52 & 15] += 1
        if any(t == 0 and k >> 52 & 15 == 7 for t, k in A): cl[c] += 1
    print('  surfaces (list, sort key, kind)', dict(kinds)); print('  figures per class', dict(sorted(cl.items())), 'instructions per picture', ins)
    # the recorded list with the new keys
    for mode in (1, 2):
        out = []; no = 0
        for h, l in K:
            q = new[mode].get((l & 0xffff, h & 0xfff))
            if q is None: no += 1; q = h >> 26
            out.append((h & 0x3ffffff | q << 26, l))
        fig = sum(1 for h, l in K if h >> 20 & 15 in (7, 8)); ch = sum(a != b for a, b in zip(out, K)); print('  mode', mode, 'recorded keys', len(K), 'figures', fig, 'without a partner in the test', no, 'keys changed', ch); out.sort(); json.dump(out, open(P + 'keys_%s_%d.json' % (sn, mode), 'w'))
    # so_near alone: made-up things
    import math
    random.seed(3); T = SC + 0x31000; EN = SC + 0x32000; no = 0
    for q in range(4000):
        lst = random.choice((0, 0, 0, 1, 2, 5, 9, 11)); sk = random.choice((4, 4, 4, 0, 9, 16, 56, 63)); ty = random.choice((5, 6, 7, 7, 8, 8, 9, 15)); k = sk << 58 | random.getrandbits(2) << 56 | ty << 52 | random.getrandbits(52); mode = random.choice((0, 1, 2, 2)); d = random.choice((5, 30, 34.9, 35, 35.1, 40, 59, 60, 61, 100, 119, 121, 1000, 1e6, 1e20)); an = random.random() * 7
        w = random.random() * 40; mx, my = eye[0] + d * math.cos(an), eye[1] + d * math.sin(an); lo = [f32(mx - w), f32(my - w), 0.]; hi = [f32(mx + w), f32(my + w), 70.]
        if q % 50 == 0: lo[q // 50 % 2] = float('nan')
        m.reset(); m.w32(W, mode); m.write(T, struct.pack('>Q', k)); m.wf(EN + 52, *lo); m.wf(EN + 64, *hi); x = m.r32(POS + 4 * lst); R = m.call(AT, T, lst, POS, END, regs={'r17': EN}, check=False); y = struct.unpack('>Q', m.read(x, 8))[0]
        fig = mode and lst == 0 and sk == 4 and ty in (7, 8); c = cls(lo, hi, eye); z = (k & ~(63 << 58) | (c + (4 if mode == 1 else 0)) << 58) if fig else k; no += bool(fig); ck(R.stop == 'ret' and not R.abi and y == z and m.r32(POS + 4 * lst) == x + 8 and all(m.r32(POS + 4 * t) == BUF + 0x1000 * t for t in range(32) if t != lst), 'alone', lst, sk, ty, mode, d, '%x %x %x' % (k, y, z), R.stop, R.abi)
    print('  so_near alone: 4000 made-up keys,', no, 'of them figures with a new sort key')
    m.close() if hasattr(m, 'close') else None
print('tests', tot, 'wrong', bad)
