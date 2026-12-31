"""kinds.py [snap]: which commands the walker meets in the lists of the drawing jobs (whole jobs, interpreter), how many of them say nothing to the filter, and how long the runs of those are"""
import sys; A = sys.argv[1:]; sys.path[:0] = ['@BO3@/build/wf2/models/v2', '@BO3@/build/wf2/models/v2/lit']; sys.argv = ['x']
import litrun as L, jobrun as J, numpy as np, collections
regs = {0x208, 0x2b8, 0x8c0, 0x8c4, 0x1680, 0x1738, 0x173c, 0x1740, 0x1828, 0x182c, 0x1830, 0x1834, 0x183c, 0x1dac, 0x1ea0, 0x1efc, 0x1fc0} | set(range(0xa20, 0xa40, 4)) | set(range(0xb80, 0xc00, 4)) | set(range(0x1f00, 0x1f80, 4))
m = J.Mem(A[0] if A else 'r20')
for n, k in (('depth', 29), ('bsp', 0), ('bsp', 7), ('sm', 1), ('lit', 2)):
    _, b, W, uo, ls, hd = L.job(m, k, 'o') if n == 'lit' else J.job(m, n, k, 'o'); fr = m.u((m.u(0xe0be58)) + 0xda268); O = J.follow(m, b, W, hd, fr); C = collections.Counter(); H = collections.Counter(); seq = []; i = 0
    while i < len(O):
        a, x, v = O[i]
        if x in ('jump', 'call', 'return'): C[x] += 1; seq.append('c')
        elif x == 0x41714 and i + 4 < len(O) and O[i + 1][1] == 0x8181c: C['draw'] += 1; seq.append('d'); i += 5; continue
        else:
            nn = len(v); mm = x & 0x1ffc; hit = any(r in regs for r in ([mm] if x >> 30 & 1 else range(mm, mm + 4 * nn, 4)))
            if hit: C['hit'] += 1; H['%x' % x] += 1; seq.append('h')
            else: C['plain n%s' % ('1' if nn == 1 else '2-4' if nn < 5 else '5-32' if nn < 33 else '>32')] += 1; H['-%x' % x] += 1; seq.append('.')
        i += 1
    s = ''.join(seq); runs = [len(r) for r in s.replace('c', '|').replace('d', '|').replace('h', '|').split('|') if r]
    print(n, k, 'commands', len(s), dict(C)); print('   runs of plain commands: %d, average %.1f, longest %d; hits:' % (len(runs), np.mean(runs), max(runs)), [(h, c) for h, c in H.most_common(80) if h[0] != '-'][:9]); print('   plain:', [(h, c) for h, c in H.most_common(80) if h[0] == '-'][:16])
