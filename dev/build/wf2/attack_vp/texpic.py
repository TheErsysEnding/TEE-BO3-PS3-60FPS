"""FOR THE LEADING SESSION (talks to the console, about 1.5 minutes): is the way over the texture of the NEW figure programs right on the real chip?
   cd @BO3@/src ; python freeze.py 0 && python ../build/wf2/attack_vp/texpic.py ; python freeze.py off
That way lies BEHIND the END bit of the program (no program of the game is built like this) and is only used when the limit of the command memory is lowered (a figure program of another map that nobody knows), so all pictures so far say nothing about it.
The frozen scene is photographed (3D picture c0f80000 like shots.py, without the menu) with the bones out of the constants (normal) and with ALL figures over the texture (limit 0x80 lower), each twice in turns. The normal limit is read from the console
(379b00, or 36fb00 with order's index lists; zpic.py 'fig' only knows 379b00). With order's lists the lowered limit also switches the shortened lists off, so this is a test of his way back too. At the end the normal limit is written again."""
import sys, re, time; sys.path.insert(0, '@BO3@/src'); sys.argv = ['x']; sys.stdout.reconfigure(encoding='utf8', errors='replace', line_buffering=True)
import numpy as np; from remote import send; from ps3 import ftp, get, T
words = lambda r: [int(x, 16) for x in re.findall(r'^[0-9a-f]{8}: ([0-9a-f]{8})', r, re.M)]
def shot(f):
    a = send(f, 'wait 300; snap c0f80000 2d0000', 40, 1.5, 1.5); assert 'snap ok' in a, a; time.sleep(1); d = get(f, T + 'tee_dump.bin'); return np.frombuffer(d[-0x2d0000:], np.uint8).reshape(720, 1024, 4)[:, :960].astype(np.int16)
f = ftp(); w = words(send(f, 'r32 1b7e508 1; r32 2552460 1', 10, 1)); print('limits', ['%x' % x for x in w[:2]]); assert len(w) >= 2 and w[0] == w[1], w
assert not w[0] & 0x80, 'the limit is lowered already: some figure program was not known, all figures use the texture (r32 2c90e40 4: third number)'
L = (w[0], w[0] - 0x80); sw = lambda k: 'w32 1b7e508 %x; w32 2552460 %x' % (L[k], L[k]); P = {}; NAME = {'c': 'constants', 't': 'texture'}
try:
    for s, k in (('c0', 0), ('t0', 1), ('c1', 0), ('t1', 1)): send(f, sw(k) + '; wait 600', 20, 1.5); P[s] = [shot(f) for _ in range(3)]
    a = send(f, 'repeat 3; ' + '; '.join('%s; wait 300; mark %s; wait 1000; mark %s' % (sw(k), 'ct'[k], 'ct'[k]) for k in (0, 1)) + '; next; ' + sw(0), 40, 1.5, 9)
finally: print(send(f, sw(0) + '; wait 300; r32 1b7e508 1; r32 2552460 1', 15, 1.5).strip()[-120:]); f.quit()
np.savez_compressed('@BO3@/build/wf2/attack_vp/check/texpic.npz', **{k: np.array(v, np.uint8) for k, v in P.items()})
def best(x, y): return min(((np.abs(a - b).max(2) > 2).sum(), i, j) for i, a in enumerate(P[x]) for j, b in enumerate(P[y]))
R = {}
for x, y in (('c0', 'c1'), ('t0', 't1'), ('c0', 't0'), ('c1', 't1')):
    _, i, j = best(x, y); d = np.abs(P[x][i] - P[y][j]).max(2); n = [int((d > t).sum()) for t in (0, 1, 2, 8)]; R[x + y] = n; print('%-9s / %-9s  max %3d   > 0: %6d   > 1: %6d   > 2: %6d   > 8: %5d' % (NAME[x[0]], NAME[y[0]], d.max(), *n))
M = [(x[1], int(x[2]), int(x[3])) for x in re.finditer(r'mark (\w) n=(\d+) t=(\d+)', a)]; Z = {'c': [], 't': []}
for (k, n0, t0), (_, n1, t1) in zip(M[::2], M[1::2]): Z[k].append((t1 - t0) / max(1, n1 - n0))
c, t = (sum(Z[k]) / max(1, len(Z[k])) for k in 'ct'); base = max(R['c0c1'][3], R['t0t1'][3]); far = max(R['c0t0'][3], R['c1t1'][3]); used = t - c > .8
print('time per picture: constants %.2f ms, texture %.2f ms (%+.2f) %s' % (c, t, t - c, '= the other way was really used' if used else '= NO CLEAR DIFFERENCE: are there figures in the picture? was the other way used at all?'))
print('RESULT:', 'WRONG: missing or torn figures? pictures in build/wf2/attack_vp/check/texpic.npz' if far > base + 40 else 'nothing shown (time the same)' if not used else 'RIGHT: the way over the texture behind END gives the same picture')
