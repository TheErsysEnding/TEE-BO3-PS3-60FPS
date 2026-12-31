import pickle, collections, sys
O = pickle.load(open('@BO3@/build/wf1/r2_waitdraw/sim/fxone.pkl', 'rb'))
for sn in O:
    for n in O[sn]:
        C = collections.Counter(); T = collections.Counter()
        for e, t, w, a, b, c, g, p, at, d in O[sn][n]: k = (g, p, at); C[k] += 1; T[k] += t / 3200
        print(sn, n, len(O[sn][n])); print('   (gets, puts, atomics): effects, us each', [(k, v, round(T[k] / v, 1)) for k, v in C.most_common(14)])
        print('   sum of the %d longest' % 20, ' '.join('%.0f' % x for x in sorted((q[1] / 3200 for q in O[sn][n]), reverse=True)[:40]))
