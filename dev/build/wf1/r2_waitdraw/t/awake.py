"""awake.py profile: who is awake while main is in each phase of the picture; how much room the second hardware thread has for the helper"""
import sys, json, collections; sys.path.insert(0, '@BO3@/src'); A = sys.argv[1:]; sys.argv = ['x']; import prof, numpy as np
k = A[0]; J = json.load(open(prof.D + k + '.prj')); TH = J['threads']; nt = len(TH); pw = J.get('words', 14); R = prof.load(k, nt, pw).astype(np.int64); ms = J['frame_ms']; n = len(R)
PR = {'sound': 900, 'draw': 1002, 'main': 1009, 'server': 1010, 'helper': 1012, 'async': 1013}
m = TH.index('main'); AW = np.array([R[:, 4 + pw * t] >> 31 == 0 for t in range(nt)]).T; order = sorted(range(nt), key=lambda t: PR[TH[t]])
run = np.zeros_like(AW); left = np.full(n, 2)
for t in order: r = AW[:, t] & (left > 0); run[:, t] = r; left = left - r
print('%d samples, picture %.2f ms; awake ms: %s; really running ms: %s; free hardware threads: two %.2f ms, one %.2f ms' % (n, ms, {TH[t]: round(AW[:, t].mean() * ms, 2) for t in range(nt)}, {TH[t]: round(run[:, t].mean() * ms, 2) for t in range(nt)}, (left == 2).mean() * ms, (left == 1).mean() * ms))
P = [(0x41d668, 'scene 41d668'), (0x43ea30, 'portalled'), (0x417d00, 'cull 417d00'), (0x43e7f0, 'fx_update'), (0x16dee0, 'cg 16dee0'), (0x1e3cf4, 'cl 1e3cf4')]
C = collections.OrderedDict(); H = [TH.index('helper'), TH.index('server')]
for i in range(n):
    c = prof.chain(R[i, 4 + pw * m:4 + pw * m + pw] & 0x7fffffff if False else [int(R[i, 4 + pw * m]) & 0x7fffffff] + [int(x) for x in R[i, 5 + pw * m:4 + pw * m + pw]]); s = set(c); ph = next((nm for a, nm in P if a in s), 'other')
    if ph == 'cg 16dee0' or ph == 'cl 1e3cf4':
        a = 0x16dee0 if ph[0:2] == 'cg' else 0x1e3cf4; j = c.index(a); ph = '%s > %x' % (ph, c[j - 1] if j else a)
    q = C.setdefault(ph, [0, 0, 0, 0, 0, 0, 0]); q[0] += 1; q[1] += run[i, m]; q[2] += AW[i, H[1]]; q[3] += run[i, H[0]]; q[4] += AW[i, H[0]]; q[5] += left[i]; q[6] += left[i] > 0
print('%-32s %7s %7s | %7s %7s %7s | free room ms' % ('phase of main', 'ms', 'main on', 'server', 'help on', 'help wt'))
for ph, q in sorted(C.items(), key=lambda x: -x[1][0]):
    if q[0] * ms / n > 0.1: f = ms / n; print('%-32s %7.2f %7.2f | %7.2f %7.2f %7.2f | %6.2f' % (ph, q[0] * f, q[1] * f, q[2] * f, q[3] * f, (q[4] - q[3]) * f, q[5] * f))
