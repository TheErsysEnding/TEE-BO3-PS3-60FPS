import fxs, sys, collections
for snap in ('fire', 'r20c'):
    m, S, A, L = fxs.run(snap); n = len(L); q = int(30 * (1 - n / 1024) + 128 * n / 1024); print('effects per job', q)
    for j in range(0, n, q):
        J = L[j:j + q]; C = collections.Counter()
        for l in J: C[fxs.cs(m, m.r32(l[3]))] += sum(l[4])
        print('job', j // q, 'effects', len(J), 'elements', [sum(l[4][k] for l in J) for k in range(4)], 'empty effects', sum(1 for l in J if not sum(l[4])), C.most_common(5))
    print('biggest effects', [(l[0] - L[0][0], fxs.cs(m, m.r32(l[3])), l[4]) for l in sorted(L, key=lambda l: -sum(l[4]))[:14]])
