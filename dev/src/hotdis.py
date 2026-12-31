"""Whole function with the time of every instruction: hotdis.py name thread fn [end]   (0.012 = ms per picture in front of the instruction that was waiting)"""
import sys, json; sys.path.insert(0, '@BO3@/src'); A = sys.argv[1:]; sys.argv = ['x']
import prof, d, numpy as np
name, th, fn = A[0], A[1], int(A[2], 16); J = json.load(open(prof.D + name + '.prj')); N = J['threads']; nt = len(N); pw = J.get('words', 14); R = prof.load(name, nt, pw).astype(np.int64); k = J['frame_ms'] / len(R)
i = N.index(th); pc = R[:, 4 + pw * i]; pc = pc[(pc >> 31) == 0]; end = int(A[3], 16) if len(A) > 3 else fn + 4
if len(A) < 4:
    while prof.fstart(end) == fn and end < fn + 0x3000: end += 4
m = pc[(pc >= fn) & (pc < end)]; T = np.bincount((m - fn) // 4, minlength=(end - fn) // 4) * k; print('%x..%x %d Befehle %.2f ms' % (fn, end, (end - fn) // 4, T.sum())); L = []
for j, a in enumerate(range(fn, end, 4)):
    l = d.line(a)
    if not l or l == 'nop' or (l.startswith('clrldi') and l.endswith(',32') and T[j] < .004): continue
    L.append('%s%x %s' % ('%.3f ' % T[j] if T[j] >= .004 else '', a & 0xffff, l))
for i in range(0, len(L), 5): print(''.join(x.ljust(36) for x in L[i:i + 5]).rstrip())
