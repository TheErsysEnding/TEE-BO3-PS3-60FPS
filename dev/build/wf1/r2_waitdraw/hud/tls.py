import sys, pickle; sys.argv += ['']; exec(open('@BO3@/build/wf1/r2_waitdraw/sim/segs.py').read().split('P = {0')[0].replace("SEG, sp = pickle.load(open(sys.argv[1], 'rb')); show = int(sys.argv[2]) if len(sys.argv) > 2 else 12", ''))
for sn in ('fire', 'r20c'):
    SEG, sp = pickle.load(open('@BO3@/build/wf1/r2_waitdraw/sim/out/hud_%s.pkl' % sn, 'rb')); P = {}
    for n, r, w in SEG: q = P.setdefault(n, [[], []]); q[0] += r; q[1] += w
    for n in P:
        if not n.startswith('HUD') and n != 'Draw2D': continue
        r, w = join(P[n][0]), join(P[n][1]); t = lambda L: ' '.join('%x..%x' % (a, b) for a, b in L if 0x10000000 <= a < 0x10100000)
        print(sn, n, '| TLS read', t(r), '| TLS written', t(w), '| read %d bytes, written %d bytes' % (sum(b - a for a, b in r), sum(b - a for a, b in w)))
        W = [(a, b) for a, b in w if not sp - 0x20000 <= a < sp + 0x1000]; print('     written:', ' '.join('%x..%x' % tuple(q) for q in join([(a & ~0xfff, (b + 0xfff) & ~0xfff) for a, b in W]))[:900])
