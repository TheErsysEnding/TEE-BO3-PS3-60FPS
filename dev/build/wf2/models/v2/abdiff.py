import sys, subprocess, os, pickle
ONE = r'''
import sys, os; T = sys.argv[1]; out = sys.argv[2]; sys.argv = ['x']; sys.path[:0] = [T, T + '/lit']; import jobrun as J, litrun as L, pickle, struct
J.H = T + '/'; m = J.Mem('fire'); fd = m.u(0xe0be58); X = L.job(m, 2, 'n', fd=fd); O = J.follow(m, X[1], X[2], X[5], m.u(fd + 0xda268)); b8 = X[2].tobytes(); R = []
for i in range(len(O)):
    r = O[i]
    if i + 3 < len(O) and O[i][1] == 0x8181c and type(O[i + 2][1]) is int and O[i + 2][1] & 0x1ffc == 0x1824:
        cnt = sum((v >> 24) + 1 for v in O[i + 2][2]); e = O[i][2][0] + 0x30000000 - X[1]; r = r + ((cnt, b8[e:e + 2 * cnt] if 0 <= e < len(b8) else None),)
    R.append(r)
pickle.dump((R, struct.unpack('>16I', X[4][J.SYM['st']:J.SYM['st'] + 64])), open(out, 'wb'))
'''
P = ['@BO3@/build/wf2/models/v2/run/d%d.pkl' % i for i in (0, 1)]
for t, o in zip(('@BO3@/build/wf2/models', '@BO3@/build/wf2/models/v2'), P): r = subprocess.run([sys.executable, '-c', ONE, t, o], capture_output=True, text=True, env=dict(os.environ, PYTHONIOENCODING='utf8')); print(r.stderr[-500:])
(a, sa), (b, sb) = [pickle.load(open(o, 'rb')) for o in P]; print(len(a), len(b)); print(sa); print(sb); n = 0
for i, (x, y) in enumerate(zip(a, b)):
    if x != y:
        n += 1
        if n < 12: print(i, '%x' % x[0], x[1] if type(x[1]) is str else hex(x[1]), [hex(v) for v in x[2]][:4], len(x) > 3 and x[3][0], '|', '%x' % y[0], y[1] if type(y[1]) is str else hex(y[1]), [hex(v) for v in y[2]][:4], len(y) > 3 and y[3][0])
print(n, 'different')
