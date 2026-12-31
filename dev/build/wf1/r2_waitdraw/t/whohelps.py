"""whohelps.py profile: while main computes PPE jobs in its waits: what does the helper do, does it have a hardware thread, what does the server do"""
import sys, json, collections; sys.path.insert(0, '@BO3@/src'); A = sys.argv[1:]; sys.argv = ['x']; import prof, numpy as np
k = A[0]; J = json.load(open(prof.D + k + '.prj')); TH = J['threads']; nt = len(TH); pw = J.get('words', 14); R = prof.load(k, nt, pw).astype(np.int64); ms = J['frame_ms']; n = len(R); f = ms / n
PR = {'sound': 900, 'draw': 1002, 'main': 1009, 'server': 1010, 'helper': 1012, 'async': 1013}; order = sorted(range(nt), key=lambda t: PR[TH[t]])
AW = np.array([R[:, 4 + pw * t] >> 31 == 0 for t in range(nt)]).T; run = np.zeros_like(AW); left = np.full(n, 2)
for t in order: r = AW[:, t] & (left > 0); run[:, t] = r; left = left - r
def ch(i, t): return prof.chain([int(R[i, 4 + pw * t]) & 0x7fffffff] + [int(x) for x in R[i, 5 + pw * t:4 + pw * t + pw]])
m, h, v = TH.index('main'), TH.index('helper'), TH.index('server'); JOBS = {0x3e7508: 'dobj', 0x43dcfc: 'sceneent', 0x43dea4: 'fx_post', 0xd1de8: 'Draw2D', 0x43e048: 'marks', 0xe4418: 'e4418', 0xe3734: 'e3734', 0xe468c: 'e468c', 0x5f9834: 'sound', 0x433b74: '433b74', 0x53f7c8: 'LuaGC'}
C = collections.defaultdict(lambda: collections.Counter())
def what(c, asleep):
    j = next((nm for a, nm in JOBS.items() if a in c), None)
    return j or ('idle' if asleep else 'other %x' % c[0] if 0x18434 not in c else 'taking')
for i in range(n):
    if not AW[i, m]: phase = 'main asleep'
    else:
        c = ch(i, m); phase = next(('main in ' + nm for a, nm in JOBS.items() if a in c), None) or ('main scene' if 0x41d668 in c else 'main else')
    x = what(ch(i, h), not AW[i, h]); C[phase]['helper ' + x + (' runs' if run[i, h] else ' WAITS for a thread' if AW[i, h] else '')] += 1; C[phase]['server ' + ('runs' if run[i, v] else 'awake' if AW[i, v] else 'asleep')] += 1; C[phase]['free'] += left[i]; C[phase][''] += 1
for p, q in sorted(C.items(), key=lambda x: -x[1]['']): print('%-18s %6.2f ms | ' % (p, q[''] * f) + '  '.join('%s %.2f' % (a, b * f) for a, b in q.most_common(16) if a and b * f > 0.015))
