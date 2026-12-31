"""ab.py [snap ..]: old filter (../) against the new one (v2) on whole jobs: is every written byte of the command memory the same, and how much SPE time does each need?  Runs each tree in its own process (same module names)"""
import sys, subprocess, os, hashlib, json
ONE = r'''
import sys, os; T = sys.argv[1]; A = sys.argv[2:]; sys.argv = ['x']; sys.path[:0] = [T, T + '/lit']; import jobrun as J, litrun as L, hashlib, numpy as np, json, struct
J.H = T + '/'
for a in A:
    m = J.Mem(a); f0 = m.u(0xe0be58)
    for fd in (f0, 0x3422080 - f0):
        for n, k in (('depth', 29), ('depth', 30), ('sm', 1), ('sm', 8), ('bsp', 0), ('bsp', 7), ('lit', 2), ('lit', 13)):
            try: X = L.job(m, k, 'n', fd=fd) if n == 'lit' else J.job(m, n, k, 'n', fd=fd)
            except SystemExit as e: print(json.dumps([a, fd, n, k, 0, 'fails', str(e)[-80:]])); continue
            # everything the chip can read: all commands (jumps followed) with their addresses, and the bytes of every index list; bytes between the lists (filling) do not count
            h = hashlib.md5(); O = J.follow(m, X[1], X[2], X[5], m.u(fd + 0xda268)); h.update(repr(O).encode()); b8 = X[2].tobytes(); nl = 0
            for i in range(len(O) - 3):
                if O[i][1] == 0x8181c and type(O[i + 2][1]) is int and O[i + 2][1] >> 18 & 0x7ff and O[i + 2][1] & 0x1ffc == 0x1824:
                    cnt = sum((v >> 24) + 1 for v in O[i + 2][2]); e = O[i][2][0] + 0x30000000 - X[1]
                    if 0 <= e < len(b8): h.update(b8[e:e + 2 * cnt]); nl += 1
            print(json.dumps([a, fd, n, k, X[0][2] / 3.192e6, h.hexdigest(), X[3], nl]))
'''
if __name__ == '__main__':
    A = sys.argv[1:] or ['r20', 'fire']; R = []
    for t in ('@BO3@/build/wf2/models', '@BO3@/build/wf2/models/v2'):
        r = subprocess.run([sys.executable, '-c', ONE, t] + A, capture_output=True, text=True, env=dict(os.environ, PYTHONIOENCODING='utf8', OPENBLAS_NUM_THREADS='1')); R.append([json.loads(l) for l in r.stdout.splitlines() if l.startswith('[')]); print(r.stderr[-1500:])
    s = [0, 0]
    for x, y in zip(*R): assert x[:4] == y[:4]; s[0] += x[4]; s[1] += y[4]; print('%-5s fd %x %-5s %2d  %.3f -> %.3f ms  %s  memory %x, own lists compared %s' % (x[0], x[1], x[2], x[3], x[4], y[4], 'SAME' if x[5] == y[5] else 'DIFFERENT', y[6] if isinstance(y[6], int) else 0, y[7:]))
    print('sum %.3f -> %.3f ms' % tuple(s))
