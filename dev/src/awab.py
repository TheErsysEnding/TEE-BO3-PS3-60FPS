"""awab.py name rounds seconds fire(0/1) name=command[,command ...] name=command ...: awake time of every thread per picture for each variant, in turns in the same scene (round 20).
The first variant is the comparison; printed are means and the paired difference over the rounds. Samples are kept in logs/zm6/<name>_<variant>.prf/.prj (readable with prof.py)."""
import sys, os, re, json, time, math; sys.path.insert(0, '@BO3@/src'); A = sys.argv[1:]; sys.argv = ['x']
from remote import send; from ps3 import *
import proftake as PT, hold, give, crowd, numpy as np
name, rounds, sec, fire = A[0], int(A[1]), float(A[2]), A[3] == '1'; V = [(a.split('=', 1)[0], a.split('=', 1)[1].replace(',', '; ')) for a in A[4:]]; f = ftp(); P = PT.known(f); T = [n for n, b in P]; nt = len(P); rec = 4 * (4 + 26 * nt)
g = give.load(f, 'minigun') if fire else 0; h = hold.cmd(f, 0x800) if fire else ''; send(f, crowd.prep(9) + ('scall %x; wait 900; %s' % (g, h) if fire else 'wait 100'), 40, 1, 9.5); D = {n: [] for n, _ in V}; W = {n: [] for n, _ in V}; FR = {n: [0, 0] for n, _ in V}
try:
    for r in range(rounds):
        for n, c in (V if r % 2 == 0 else V[::-1]):
            a = send(f, '%s; %s; wait 400; mark prof; prof %d 700 ef0 0 f00 %s; mark ende' % (crowd.HOME, c, sec * 1000, ' '.join('%x' % b for _, b in P)), sec + 25, 1.5, sec + 1); m = re.search(r'mark prof n=(\d+) t=(\d+).*mark ende n=(\d+) t=(\d+)', a, re.S); n0, t0, n1, t1 = map(int, m.groups())
            time.sleep(.5); d = get(f, '/dev_hdd0/tmp/tee_dump.bin'); time.sleep(1); d = d[:len(d) // rec * rec]; X = np.frombuffer(d, '>u4').reshape(-1, rec // 4); fm = (t1 - t0) / max(1, n1 - n0); D[n].append(d); FR[n][0] += t1 - t0; FR[n][1] += n1 - n0
            W[n].append([fm] + [(X[:, 4 + 26 * i] >> 31 == 0).mean() * fm for i in range(nt)])
finally: print(send(f, hold.cmd(f, 0) + '; ' + V[0][1] + '; where', 15, 1.5).strip()[-120:-30]); f.quit()
b = np.array(W[V[0][0]]); print('%-10s %s' % ('', ' '.join('%-16s' % x for x in ['Bild'] + T)))
for n, _ in V:
    w = np.array(W[n]); e = w - b; k = len(w); s = e.std(axis=0, ddof=1) / math.sqrt(k) if k > 1 else e[0] * 0
    print('%-10s %s' % (n, ' '.join('%-16s' % ('%.2f' % m) for m in w.mean(axis=0)))); n != V[0][0] and print('%-10s %s' % ('', ' '.join('%-16s' % ('%+.2f +- %.2f' % q) for q in zip(e.mean(axis=0), s))))
    open(PT.D + '%s_%s.prf' % (name, n), 'wb').write(b''.join(D[n])); json.dump(dict(threads=T, frame_ms=FR[n][0] / FR[n][1], words=26, build=os.environ.get('BUILD', '')), open(PT.D + '%s_%s.prj' % (name, n), 'w'))
