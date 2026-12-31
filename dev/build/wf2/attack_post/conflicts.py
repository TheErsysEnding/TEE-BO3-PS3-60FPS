"""all parts of build/wf2 (and the live configs) against attack_post/part.json: same words, same code place, same work memory"""
import json, glob, os, sys; sys.stdout.reconfigure(encoding='utf8', errors='replace')
def info(p):
    try: J = json.load(open(p, encoding='utf8'))
    except Exception as e: return None
    if not isinstance(J, dict) or 'parts' not in J or 'at' not in J: return None
    at = int(J['at'], 16); wk = int(J.get('work', '0'), 16); R = {'words': {}, 'code': [], 'work': []}; d = os.path.dirname(p) + '/'
    for n, v in J['parts'].items():
        z = v.get('zero', 0); z = int(z, 16) if isinstance(z, str) else z; w0 = int(v['work'], 16) if 'work' in v else wk
        f = d + n + '.bin'; l = os.path.getsize(f) if os.path.exists(f) else None; a0 = int(v['at'], 16) if 'at' in v else at
        if l is not None: R['code'].append((a0, a0 + l, n)); at = a0 + l + 63 & ~63
        if z: R['work'].append((w0, w0 + z, n)); wk = w0 + z + 127 & ~127
        for q in v.get('places', []): R['words'].setdefault(int(q[0], 16), []).append((n, q[1], q[2]))
    return R
P = {}
for p in sorted(glob.glob('@BO3@/build/wf2/**/part*.json', recursive=True) + glob.glob('@BO3@/build/live/*.json')):
    p = p.replace('\\', '/'); r = info(p)
    if r: P[p.replace('@BO3@/build/', '')] = r
me = 'wf2/attack_post/part.json'; M = P[me]; ov = lambda a, b: a[0] < b[1] and b[0] < a[1]
print('mine: code', [('%x' % a, '%x' % b, n) for a, b, n in M['code']], 'work', [('%x' % a, '%x' % b, n) for a, b, n in M['work']])
for p, r in P.items():
    if p == me: continue
    w = [('%x' % a, r['words'][a][0], M['words'][a][0][0]) for a in r['words'] if a in M['words']]; c = [('%x-%x' % x[:2], x[2], y[2]) for x in r['code'] for y in M['code'] if ov(x, y)]; k = [('%x-%x' % x[:2], x[2], y[2]) for x in r['work'] for y in M['work'] if ov(x, y)]
    s = '%-52s code %s work %s' % (p, ' '.join('%x-%x' % x[:2] for x in r['code'][:1] + r['code'][-1:]), ' '.join('%x-%x' % x[:2] for x in r['work'][:1] + r['work'][-1:]))
    if '-v' in sys.argv or w or c or k: print(s, '\n      ' + ' '.join(('SAME WORDS %s' % w if w else '', 'CODE %s' % c if c else '', 'WORK %s' % k if k else '')))
