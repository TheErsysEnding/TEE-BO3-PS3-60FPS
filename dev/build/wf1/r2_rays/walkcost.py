"""walkcost.py snap part|-: cost of the entity walks in the main picture (movement 192fa0, rays 1925cc) by function and by cause"""
import sys; sys.path.insert(0, '@BO3@/build/wf1/r2_rays'); from tpic import *; from cap import own, tree
snap, part = A[0], A[1]; m = rig(snap, 'main'); m.option('cleanstack', 1); S = {}
if part != '-': W, S, K = load_parts(m, part.split(','))
own(m); m.symbols(S, True); m._st = None; m.costs('game'); m.option('mode', 2); m.option('coldcache'); x = run(m, 'main'); p = m.profile(); m.option('mode', 0)
print(snap, part, '%.3f ms' % (x.cyc / 3192e3)); T = 0
for f in (0x192fa0, 0x192c40, 0x192670, 0x5a1e04, 0x192278, 0x191a78, *[v for k, v in S.items() if k.startswith('walk:')]):
    w = p.causes(f); t = sum(w.values())
    if t > 300: print('%-22s %7.0f cycles  %s' % (m.name(f), t, ' '.join('%s %.0f' % (k, v) for k, v in list(w.items())[:9])))
tree(m, p, 0x192fa0, 0.004, 3); tree(m, p, 0x1925cc, 0.004, 1); m.close()
