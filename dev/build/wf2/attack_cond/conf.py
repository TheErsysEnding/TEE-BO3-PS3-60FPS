"""conf.py [my file]: words, code room and work memory of my part against every other part file in build/wf2, build/wf1 and the lead's lists"""
import json, glob, sys, os
A = '@BO3@/build/wf2/attack_cond/'; f = sys.argv[1] if len(sys.argv) > 1 else 'live_a.json'; J = json.load(open(A + f)); mine = {int(p[0], 16): (n, p[2]) for n, q in J['parts'].items() for p in q['places']}
print(f, len(mine), 'words, %x..%x' % (min(mine), max(mine))); seen = 0
for g in sorted(set(glob.glob('@BO3@/build/wf2/**/*.json', recursive=True) + glob.glob('@BO3@/build/wf1/**/*.json', recursive=True) + glob.glob('@BO3@/build/live/*.json'))):
    g = g.replace(os.sep, '/')
    if '/attack_cond/' in g or os.path.getsize(g) > 3e6: continue
    try: K = json.load(open(g, encoding='utf8'))
    except Exception: continue
    W = []
    if isinstance(K, dict) and isinstance(K.get('parts'), dict):
        for n, q in K['parts'].items():
            if isinstance(q, dict) and isinstance(q.get('places'), list): W += [(int(p[0], 16), n, p[2]) for p in q['places'] if isinstance(p, list) and len(p) == 3 and isinstance(p[0], str)]
        W += [(int(p[0], 16), 'words', p[2]) for p in K.get('words', []) if isinstance(p, list) and len(p) == 3]
    elif isinstance(K, list) and K and all(isinstance(p, list) and len(p) == 3 and isinstance(p[0], str) for p in K):
        try: W = [(int(p[0], 16), 'list', p[2]) for p in K]
        except ValueError: continue
    if not W: continue
    seen += 1; h = [(a, n, w) for a, n, w in W if a in mine]
    if h: print('  %-60s %d common words (%d with the same new value), parts %s, %x..%x' % (g[len('@BO3@/build/'):], len(h), sum(mine[a][1] == w for a, n, w in h), sorted({n for _, n, _ in h}), min(a for a, _, _ in h), max(a for a, _, _ in h)))
print('part files looked at', seen)
