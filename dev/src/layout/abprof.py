"""abprof.py name rounds s fire(0/1): sampling profile in turns with the old (words 0) and the dense layout (words 1) in the same scene -> name_0, name_1 (one file each, all rounds joined) and the awake time of every thread per picture"""
import sys, os, re, json, time; sys.path.insert(0, '@BO3@/src'); sys.path.insert(0, '@BO3@/src/layout'); A = sys.argv[1:]; sys.argv = ['x']
from remote import send; from ps3 import *; import proftake as PT, hold, give, crowd, numpy as np
name, rounds, sec, fire = A[0], int(A[1]), float(A[2]), A[3] == '1'; V = A[4:] or ['words 0', 'words 1']; f = ftp(); g = give.load(f, 'minigun') if fire else 0; h = hold.cmd(f, 0x800) if fire else ''
P = PT.known(f) or PT.pick(PT.threads(f)[1])[0]; print([n for n, b in P]); D = [[], []]; F = [[0, 0], [0, 0]]
send(f, crowd.prep(9) + ('scall %x; wait 900; %s' % (g, h) if fire else 'wait 100'), 40, 1, 9.5)
try:
    for r in range(rounds):
        for v in ((0, 1) if r % 2 == 0 else (1, 0)):
            a = send(f, '%s; %s; wait 400; mark prof; prof %d 700 ef0 0 f00 %s; mark ende' % (crowd.HOME, V[v], sec * 1000, ' '.join('%x' % b for n, b in P)), sec + 25, 1.5, sec + 1); m = re.search(r'mark prof n=(\d+) t=(\d+).*mark ende n=(\d+) t=(\d+)', a, re.S); n0, t0, n1, t1 = map(int, m.groups()); F[v][0] += t1 - t0; F[v][1] += n1 - n0
            time.sleep(.5); D[v].append(get(f, '/dev_hdd0/tmp/tee_dump.bin')); time.sleep(1)
finally: print(send(f, hold.cmd(f, 0) + '; ' + V[1] + '; where', 15, 1.5).strip()[-120:]); f.quit()
nt = len(P); rec = 4 * (4 + 26 * nt); lo, hi = 0xd15580, 0xdc3600
for v in (0, 1):
    d = b''.join(x[:len(x) // rec * rec] for x in D[v]); open(PT.D + '%s_%d.prf' % (name, v), 'wb').write(d); fm = F[v][0] / F[v][1]; json.dump(dict(threads=[n for n, b in P], frame_ms=fm, words=26, build=os.environ.get('BUILD', '')), open(PT.D + '%s_%d.prj' % (name, v), 'w'))
    X = np.frombuffer(d, '>u4').reshape(-1, rec // 4).astype(np.int64); s = '%s %.2f ms je Bild (%d Stichproben)  wach:' % (V[v], fm, len(X))
    for i, (n, b) in enumerate(P): p = X[:, 4 + 26 * i]; w = p >> 31 == 0; q = p & 0x7fffffff; s += '  %s %.2f (im neuen Bereich %.0f %%)' % (n, w.mean() * fm, 100 * ((q >= lo) & (q < hi) & w).sum() / max(1, w.sum()))
    print(s)
