"""karte.py [header address switch address: not needed, both are read out of the running game]   (needs the console: only for the leading session)
In a picture that stands still (freeze.py 0, or freeze.py 0 fire, before; freeze.py off afterwards) with the part 'cut' installed (words 1): lets the lists fill up, then takes the 12 MB of the shadow maps out of the chip's memory with the switch
0, 1, 0, 1 and compares every depth value bit by bit. Must be: 0 different values between old and new (as between old and old). Prints the counters of the part before and after. karte.py list = only shows the commands (offline)"""
import os, sys, re, time; os.environ.setdefault('OPENBLAS_NUM_THREADS', '1'); A = sys.argv[1:]; sys.argv = ['x']; sys.path.insert(0, '@BO3@/src'); sys.stdout.reconfigure(encoding='utf8', errors='replace', line_buffering=True)
off = A[:1] == ['list']; A = A[1:] if off else A; H, S = (int(A[0], 16), int(A[1], 16)) if len(A) > 1 else (0x2c9e900, 0x2c9e980); AD, N = 0xc17b0000, 0xc00000
def cmds(H, S): w = 'code' if S < 0x2000000 else 'w32'; return ['%s %x %d; wait 700; snap %x %x' % (w, S, k, AD, N) for k in (0, 1, 0, 1)], '%s %x 1; wait 6000; r32 %x 25' % (w, S, H), w
C, FILL, W = cmds(H, S)
def head(a):
    m = re.search(r'%08x:((?: [0-9a-f]{8}){20,})' % H, a); w = [int(x, 16) for x in m[1].split()] if m else None
    if not w: print(a.strip()[-600:]); return None
    print('switch %d, start of the pools %x, state %d (3 = ready, 9 = given up), pictures counted %d, lists made %d (%d -> %d triangles); short lists / triangles saved in the last job: far %d / %d, near %d / %d, last lamp %d / %d'
          % (w[0], w[1], w[2], w[3] // 2, w[8], w[9], w[10], w[13], w[14] // 3, w[17], w[18] // 3, w[21], w[22] // 3)); return w
if off: print('\n'.join([FILL] + C)); sys.exit()
from remote import send; from ps3 import ftp, get, T; import numpy as np, karte2; f = ftp()
try:
    karte2.A = ['8'] + A; q = karte2.places(f, send); assert q, 'nothing written'; H, S = q; C, FILL, W = cmds(H, S)            # both addresses out of the running game, checked before the first write
    w = head(send(f, FILL, 30, 1.5, 6)); assert w and w[2] == 3, 'the part is not ready'
    P = []
    for k, c in enumerate(C):
        a = send(f, c, 40, 1.5, 1.5); assert 'snap ok' in a, a; time.sleep(2); d = get(f, T + 'tee_dump.bin'); assert len(d) >= 72 + N; P.append(np.frombuffer(d[72:72 + N], '>u4').reshape(-1, 1024) >> 8); del d
    for i, j, n in ((0, 2, 'old against old'), (0, 1, 'old against new'), (2, 3, 'old against new, once more'), (1, 3, 'new against new')):
        z = P[i] != P[j]; print('%-28s %6d of %d depth values differ (lamps %d, near sun map %d, far sun map %d)' % (n + ':', z.sum(), z.size, z[:1024].sum(), z[1024:2048].sum(), z[2048:].sum()))
    head(send(f, '%s %x 1; wait 300; r32 %x 25' % (W, S, H), 15, 1.5))
finally: f.quit()
