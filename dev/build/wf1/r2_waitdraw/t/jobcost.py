"""jobcost.py profile: time of the job machinery by thread (own time of its functions) and by the job functions"""
import sys, json, collections; sys.path.insert(0, '@BO3@/src'); A = sys.argv[1:]; sys.argv = ['x']; import prof, numpy as np
k = A[0]; J = json.load(open(prof.D + k + '.prj')); TH = J['threads']; nt = len(TH); pw = J.get('words', 14); R = prof.load(k, nt, pw).astype(np.int64); ms = J['frame_ms']; n = len(R)
from strref import own
MACH = {0x18434, 0x18320, 0x18140, 0x965820, 0x9653f4, 0x61e1a8, 0x61e1cc, 0x61e53c, 0x61e640, 0x192ec, 0x19428, 0x17844, 0x61e10c, 0x1807c, 0x18c68, 0x1719c, 0x177e0, 0x61e378, 0x61e210, 0x17294}
for th in ('main', 'helper', 'server'):
    if th not in TH: continue
    t = TH.index(th); S = collections.Counter(); CA = collections.Counter(); JF = collections.Counter(); aw = 0
    for i in range(n):
        pc = int(R[i, 4 + pw * t]); 
        if pc >> 31: continue
        aw += 1; c = prof.chain([pc & 0x7fffffff] + [int(x) for x in R[i, 5 + pw * t:4 + pw * t + pw]]); f = c[0]
        S[f] += 1
        nm = prof.name(f) if hasattr(prof, 'name') else '%x' % f
        if f in MACH or 0xd20100 <= f < 0xd20600 or 'leaf_sys_job' in str(nm): CA[(('%x' % f), ' < '.join('%x' % x for x in c[1:5]))] += 1
        for j, x in enumerate(c):
            if x in (0x18434,) and j: JF['%x' % c[j - 1]] += 1; break
    f = ms / n; print('=====', th, 'awake %.2f ms' % (aw * f)); T = collections.Counter()
    for (a, c), v in CA.items(): T[a] += v
    print(' own time of the machinery:', '  '.join('%s %.3f' % (a, v * f) for a, v in T.most_common(20)), '| sum %.3f' % (sum(T.values()) * f))
    for (a, c), v in CA.most_common(24): print('    %6.3f  %s < %s' % (v * f, a, c))
    print(' below 18434:', '  '.join('%s %.3f' % (a, v * f) for a, v in JF.most_common(24)))
