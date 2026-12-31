"""injob.py profile fn[,fn]: in which waits does main compute the job function fn (chain above 18434), and how long are the visits"""
import sys, json, collections; sys.path.insert(0, '@BO3@/src'); A = sys.argv[1:]; sys.argv = ['x']; import prof, numpy as np
k = A[0]; F = [int(x, 16) for x in A[1].split(',')]; J = json.load(open(prof.D + k + '.prj')); TH = J['threads']; nt = len(TH); pw = J.get('words', 14); R = prof.load(k, nt, pw).astype(np.int64); ms = J['frame_ms']; n = len(R); f = ms / n
t = TH.index('main'); C = {x: collections.Counter() for x in F}
for i in range(n):
    pc = int(R[i, 4 + pw * t])
    if pc >> 31: continue
    c = prof.chain([pc & 0x7fffffff] + [int(x) for x in R[i, 5 + pw * t:4 + pw * t + pw]])
    for x in F:
        if x in c: j = c.index(x); C[x][' < '.join('%x' % y for y in c[j + 1:j + 9])] += 1
for x in F:
    print('%x on main: %.3f ms' % (x, sum(C[x].values()) * f))
    for q, v in C[x].most_common(8): print('   %.3f  %s' % (v * f, q))
