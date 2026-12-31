"""cpuprof.py config.json snap main|server [set=1] [n=60]: which functions the cycles of the model go to in a whole picture (main thread or server frame of a snapshot) with the new parts switched on (set 0 = without).
Own code is named after its part. Prints own cycles (ms at 3192 MHz with the costs of the running game), instructions, calls, inclusive cycles, what the cycles were spent with. PC only, 500 MB, about a minute."""
import sys; sys.stdout.reconfigure(encoding='utf8', errors='replace'); A = sys.argv[1:]; O = dict(x.split('=') for x in A if '=' in x); P = [x for x in A if '=' not in x]; who = P[2]; k = O.get('set', '1'); top = int(O.get('n', '60'))
src = open('@BO3@/build/wf1/lead/allpic.py', encoding='utf8').read().split('\nbad = 0')[0]; sys.argv = ['x', P[0], P[1], who, k]; exec(compile(src, 'allpic', 'exec'))
m = machine1(who, k); m.costs('game'); m.option('mode', 2); m.option('coldcache')
r = run(m, who); print('erster Lauf: %d instructions, %s' % (r.n, m.where(r)[:70])); KEEP = [(a, b) for a, o, b in m.changed() if LO <= a < HI or 0x35a00000 <= a < 0x35c00000]; m.reset(); [m.write(a, b) for a, b in KEEP]; m.clearprofile()                  # the first run warms the caches; reset = memory as before
r = run(m, who); p = m.profile(); MS = 3192e3; W = p.WHY
import numpy as np
C = json.load(open(P[0])); PL_ = []                                                          # own code: ranges of the parts
try:
    for q in info if isinstance(info, (list, tuple)) else info.items() if isinstance(info, dict) else []: PL_.append(q)
except Exception: pass
f = p.functions(); tot = sum(x[2] for x in f); print('%s %s set %s: %d instructions, %.2f ms by the model, end %s' % (P[1], who, k, r.n, tot / MS, m.where(r)[:60])); t = m.fstarts(); idx = np.maximum(t.searchsorted(p.A['a'], 'right').astype(np.int64) - 1, 0)
print(' function                                       own ms   instr   calls   incl ms   ns/call | spent with')
for x in f[:top]:
    q = p.A[idx == t.searchsorted(x[0], 'right') - 1]; w = q['w'].sum(0, dtype=np.float64); s = w.sum() or 1; o = np.argsort(-w)[:4]
    print(' %-44s %7.3f %7d %7d %8.3f %8.0f | %s' % (m.name(x[0])[:44] if hasattr(m, 'name') else '%x' % x[0], x[2] / MS, x[1], x[4], x[6] / MS, x[6] / max(1, x[4]) / 3.192, ' '.join('%s %d%%' % (W[i], 100 * w[i] / s) for i in o)))
json.dump([[x[0], x[1], x[2], x[4], x[5], x[6]] for x in f], open('@BO3@/logs/cpuprof_%s_%s_%s.json' % (P[1].replace('/', '_'), who, k), 'w'))
# ---- own code: hottest straight pieces between d66000 and dc3600
H = sorted(((c, a, b, n, i) for a, b, n, i, c in p.blocks() if 0xd66000 <= a < 0xdc3600), reverse=True)[:12]; print('hottest pieces of the new parts (ms, from, to, times, instructions):'); [print('  %.3f %x..%x %d %d' % (c / MS, a, b, n, i)) for c, a, b, n, i in H]
PLACES = []
import re
for q in open(P[0].replace('.json', '.lst'), encoding='utf8', errors='replace'):
    g = re.match(r'(\w+) +(\d+) Byte bei (\w+)', q)
    if g: PLACES.append((int(g[3], 16), int(g[2]), g[1]))
print('new parts, own cycles (ms):'); own = []
for a, n, name in PLACES:
    q = p.A[(p.A['a'] >= a) & (p.A['a'] < a + n)]
    if len(q): own.append((float(q['c'].sum(dtype=np.float64)) / MS, int(q['n'].sum(dtype=np.int64)), name))
for c, n, name in sorted(own, reverse=True): print('  %-28s %.3f ms %7d' % (name, c, n))
print('  all new parts %.3f ms' % sum(x[0] for x in own))
