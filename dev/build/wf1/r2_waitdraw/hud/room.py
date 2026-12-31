"""room.py profile: while main computes, what does the second hardware thread do, by phase of main"""
import sys; src = open('@BO3@/build/wf1/r2_waitdraw/t/awake.py').read().split("P = [(0x41d668")[0]; exec(src)
P = [(0x53deb4, 'HUD layout'), (0x53d948, 'HUD render'), (0x41d668, 'scene 41d668'), (0x43ea30, 'portalled'), (0x417d00, 'cull 417d00'), (0x43e7f0, 'fx_update'), (0xe48d0, 'e48d0'), (0x5934ec, 'physics'), (0x16dee0, 'cg 16dee0'), (0x1e3cf4, 'cl 1e3cf4')]
C = collections.OrderedDict(); H, V = TH.index('helper'), TH.index('server')
for i in range(n):
    c = [int(R[i, 4 + pw * m]) & 0x7fffffff] + [int(x) for x in R[i, 5 + pw * m:4 + pw * m + pw]]; c = prof.chain(R[i, 4 + pw * m:4 + pw * m + pw] & 0x7fffffff if False else c); s = set(c); ph = next((nm for a, nm in P if a in s), 'other')
    q = C.setdefault(ph, np.zeros(8)); a = run[i, m]; q[0] += 1; q[1] += a
    if a: q[2] += run[i, V]; q[3] += run[i, H]; q[4] += left[i] > 0; q[5] += (left[i] == 0) & ~run[i, V] & ~run[i, H]
    else: q[6] += left[i]; q[7] += AW[i, H] and not run[i, H]
f = ms / n; print('%-16s %7s %7s | while main computes: %7s %7s %7s %7s | main asleep: free threads' % ('phase', 'ms', 'main on', 'server', 'helper', 'FREE', 'others')); t = np.zeros(8)
for ph, q in sorted(C.items(), key=lambda x: -x[1][0]): t += q; print('%-16s %7.2f %7.2f |                      %7.2f %7.2f %7.2f %7.2f | %6.2f' % ((ph,) + tuple(q[:7] * f)))
print('%-16s %7.2f %7.2f |                      %7.2f %7.2f %7.2f %7.2f | %6.2f' % (('sum',) + tuple(t[:7] * f)))
