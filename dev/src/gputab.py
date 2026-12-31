"""Time of the graphics chip per drawing step: gputab.py name [phase ...]   ms per picture, columns = phases (mean of their windows)"""
import sys, re
n = sys.argv[1]; want = sys.argv[2:]; t = open('@BO3@/logs/zm6/' + n + '.txt', encoding='latin1').read(); P, O, H = {}, [], {}
M = [(m[1], int(m[2]) / 1000) for m in re.finditer(r'mark (\S+) (?:n=\d+ )?t=(\d+)ms', open('@BO3@/logs/zm6/' + n + '_marks.txt').read())]; R = [(M[i][0], M[i][1], M[i+1][1]) for i in range(0, len(M) - 1, 2)]
for b in re.split(r'\n(?==== t=)', t):
    m = re.match(r'=== t=(\d+)s.*?PHASE (\S+)', b.split('\n')[0]); g = re.search(r'-- RSX-Zeit:.*?\| Bildabstand\s+([\d.]+) ms, Bilder (\d+), ohne Platz (\d+)', b)
    if not m or not g or not any(p == m[2] and a - 1.05 <= int(m[1]) <= e + 1.5 for p, a, e in R): continue
    p = m[2]
    if want and p not in want: continue
    if p not in O: O.append(p)
    H.setdefault(p, []).append((float(g[1]), int(g[2]), int(g[3])))
    for i, q in enumerate(re.finditer(r'^G\s+([\d.]+?\d\d)\s*([\d.]+) ([0-9a-f]{8}) (.*)$', b, re.M)): P.setdefault((i, q[4].strip()), {}).setdefault(p, []).append((float(q[1]), float(q[2])))
print(' ' * 34 + ''.join('%9s' % p[:8] for p in O)); mean = lambda v: sum(v) / len(v)
print('%-34s' % 'Bildabstand' + ''.join('%9.2f' % mean([h[0] for h in H[p]]) for p in O)); print('%-34s' % 'ohne Platz' + ''.join('%9d' % sum(h[2] for h in H[p]) for p in O))
for k in sorted(P, key=lambda k: k[0]):
    v = [mean([x[0] for x in P[k][p]]) if p in P[k] else 0 for p in O]
    if max(v) >= .02: print('%2d %-31s' % k + ''.join('%9.2f' % x for x in v))
