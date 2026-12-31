"""gain.py gen: what the shortener saves for every template and every kind of marks: does it pass the rule 'at least 40/256'?  The FIRST program of a template decides for all later ones (table of fpo_spu.c)"""
import sys; A = sys.argv[1:]; sys.argv = ['x']
from lib import *; import importlib, collections
gen = importlib.import_module(A[0]); T = templates(); P = {t: gen.assemble(t) if hasattr(gen, 'assemble') else G0.asm(gen.text(t)) for t in ROLE}; C = []; N = []
E = ((.107747, 0, 9.28104, 9.28104), 1, (.486666, .681025, .805775)); n0 = (4 * 63 / 64, .1 / 64)
for (t, d, k, l, f) in mats():
    for w in ((0, 1) if 'k' in ROLE[t] else (1,)):
        for one, ww in ((0, 0), (1, 0), (0, 1), (1, 1), (0, -1), (1, -1)):
            if ww and BL[t] >= 2: continue
            v = nums(t, (d[0], float(w), float(one), float(ww)), k, l, f, *E, n0); p, c = P[t]; C.append((t, w, one, ww)); N.append((fill(p, [(i, 0, x) for i, x in c.items()], v), getattr(gen, 'REGS', {}).get(t, 8)))
blob(N, 'x/g0.blob'); wsl('sh @BO3_WSL@/build/wf2/attack_sprite/pd/run.sh short x/g0.blob x/g1.blob'); S = unblob('x/g1.blob'); R = collections.defaultdict(list)
for c, (a, _), (b, r) in zip(C, N, S): R[c].append((len(a) // 16, len(b) // 16, r))
for c in sorted(R):
    q = R[c]; g = [256 * (a - b) / a for a, b, r in q]; print('%s white %d one picture %d w %2d: units %3d -> %3d..%3d  gain %5.1f..%5.1f of 256  %s  (%d number sets)' % (*c, q[0][0], min(b for a, b, r in q), max(b for a, b, r in q), min(g), max(g), 'worth it' if min(g) >= 40 else 'NOT worth it' if max(g) < 40 else 'MIXED %d of %d not' % (sum(x < 40 for x in g), len(g)), len(q)))
