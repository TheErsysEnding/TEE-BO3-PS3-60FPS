"""keep.py: do the kept shadow maps of the lamps show the same as freshly drawn ones?  (needs the console: only for the leading session, with the part keep in the game: partlive.py ... upload, words 1)
keep.py karte           in a picture that stands still (freeze.py 0 before, freeze.py off afterwards): takes the 4 MB of the four maps out of the chip's memory: as they are now (kept since long when the switch was on before),
                        then switch 0 (drawn anew by the game), 1 (kept), 0, and compares every depth value bit by bit.  Must be: 0 different values everywhere.  The switch has its old value afterwards
keep.py zahl [seconds]  in the running game: how many maps were kept and drawn, and why drawn (counters of the part)
keep.py list            only shows the commands (offline)   |   keep.py test   tests the comparison with the recorded pictures (offline)"""
import os, sys, re, time; os.environ.setdefault('OPENBLAS_NUM_THREADS', '1'); A = sys.argv[1:] or ['list']; sys.argv = ['x']; sys.path.insert(0, '@BO3@/src'); sys.stdout.reconfigure(encoding='utf8', errors='replace', line_buffering=True)
import numpy as np
W = int(os.environ.get('LK', '2c9c000'), 16); AD, N = 0xc17b0000, 0x400000; WHY = ['-', 'other things in the light', 'turn of the refresh', 'unknown thing or too many', 'list was not finished', 'list may not be kept', 'commands of the list changed']
SNAP = 'snap %x %x' % (AD, N)
def words(a):
    m = re.search(r'%08x:((?: [0-9a-f]{8}){8})' % W, a); return [int(x, 16) for x in m[1].split()] if m else None
def show(w, o=None):
    d = [w[i] - (o[i] if o else 0) & 0xffffffff for i in range(8)]; n = d[1] + d[2]
    print('switch %d; maps kept %d, drawn %d%s; comparisons %d, lists read %d; last reason for drawing: %s; last unknown key %08x' % (w[0], d[1], d[2], ' = %.1f %% kept' % (100 * d[1] / n) if n else '', d[5], d[6], WHY[w[3]] if w[3] < 7 else w[3], w[4]))
def compare(x, y, name):
    """x, y: 4 MB as big endian words; map = 512 x 512 words of 32 bits, depth in the upper 24"""
    r = []
    for i in range(4):
        a, b = (v[i * 0x40000:(i + 1) * 0x40000] for v in (x, y)); z = a != b; d = np.abs((a >> 8).astype(np.int64) - (b >> 8).astype(np.int64)); r.append((int(z.sum()), int(d.max())))
    print('%-34s different values (largest difference, units of 24 bit) lamp 1: %d (%d), lamp 2: %d (%d), lamp 3: %d (%d), lamp 4: %d (%d)%s' % ((name + ':',) + tuple(q for p in r for q in p) + ('   the same' if not any(p[0] for p in r) else '   DIFFERENT',))); return sum(p[0] for p in r)
if A[0] == 'list': print('\n'.join(['r32 %x 8' % W, SNAP] + ['w32 %x %d; wait 1500; %s' % (W, k, SNAP) for k in (0, 1, 0)])); sys.exit()
if A[0] == 'test':
    sys.path.insert(0, '@BO3@/build/wf2/sim'); import recfile; M = [np.frombuffer(recfile.Rec(n).at(AD, N).tobytes(), '>u4') for n in ('frame2', 'frame3')]; x = compare(M[0], M[1], 'frame2 against frame3'); c = M[1].copy(); c[0x40000 + 5] ^= 0x300; y = compare(M[0], c, 'one value changed'); assert x == 0 and y == 1; print('test right'); sys.exit()
from remote import send; from ps3 import ftp, get, T; f = ftp()
try:
    w = words(send(f, 'r32 %x 8' % W, 15, 1.5)); assert w and w[0] < 3, 'the part is not in the game?'
    if A[0] == 'zahl':
        n = float(A[1]) if len(A) > 1 else 20; k = words(send(f, 'wait %d; r32 %x 8' % (n * 1000, W), n + 20, 1.5, n)); assert k, 'no answer'; show(k, w)
    elif A[0] == 'karte':
        show(w); P = []
        for c in [SNAP] + ['w32 %x %d; wait 1500; %s' % (W, k, SNAP) for k in (0, 1, 0)]:
            a = send(f, c, 40, 1.5, 2); assert 'snap ok' in a, a[-300:]; time.sleep(1.5); d = get(f, T + 'tee_dump.bin'); assert len(d) >= 72 + N, len(d); P.append(np.frombuffer(d[72:72 + N], '>u4').copy()); del d
        b = compare(P[1], P[3], 'drawn against drawn'); q = compare(P[0], P[1], 'as they were against drawn'); r = compare(P[2], P[3], 'kept against drawn'); show(words(send(f, 'w32 %x %d; r32 %x 8' % (W, w[0], W), 15, 1.5)) or w)
        print('RESULT:', 'the scene does not stand still, freeze it first' if b else 'the kept maps are the same bit by bit' if not q + r else 'THE KEPT MAPS ARE DIFFERENT: %d and %d values' % (q, r))
finally: f.quit()
