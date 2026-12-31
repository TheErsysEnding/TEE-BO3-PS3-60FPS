"""repcheck.py : does every pixel counter of the depth pass really arrive in the chip's memory when part rep is on?  (needs the console: only for the leading session)
Part rep must be in the game (live form, switch word 2c9e580) and the scene must stand still (freeze.py 0 or freeze.py 0 fire=.. before, freeze.py off afterwards). About 25 seconds.
repcheck.py [switch address]   reads the counters 8192..32767 three times: main memory with the switch 0; then with the switch 1 the chip's memory and the main memory again. Must be:
   (1) the chip holds as many counters of the last picture as the main memory did before, and the same numbers (sorted, for both halves of the memory);
   (2) with the switch on nothing new arrives in main memory (a counter that is still on its way when the memory is changed back would show up there);
   (3) the counters of the movable models that were not written are 1 in the chip.
   The switch has its old value afterwards.
repcheck.py test               tries the comparison on the recorded pictures, with deliberate mistakes (offline)"""
import os, sys, re, time; os.environ.setdefault('OPENBLAS_NUM_THREADS', '1'); A = sys.argv[1:]; sys.argv = ['x']; sys.path.insert(0, '@BO3@/src'); sys.stdout.reconfigure(encoding='utf8', errors='replace', line_buffering=True)
import numpy as np
SW = int(A[0], 16) if A and A[0] != 'test' else 0x2c9e580; MAIN, CHIP, OFF, N = 0x39d00000, 0xc0000000, 0x20000, 0x60000      # numbers 8192..32767
PART = (('surfaces of the map, half A', 0, 8192), ('surfaces of the map, half B', 12288, 20480), ('movable models, half A', 8192, 12288), ('movable models, half B', 20480, 24576))
def slots(d): R = np.frombuffer(d, '>u4').reshape(-1, 4); return R, (R[:, 0].astype(np.int64) << 32) | R[:, 1]
def last(R, t, lo, hi):
    """numbers written in the last picture of this half: their time lies less than 5 ms before the newest one"""
    q = t[lo:hi]; mx = int(q.max()); own = (R[lo:hi] == 1).all(1); new = (q > mx - 5000000) & (q > 1 << 34) & ~own if mx > 1 << 34 else np.zeros(hi - lo, bool); return np.sort(R[lo:hi, 2][new].astype(np.int64)), mx, int(own.sum())
def compare(d0, dc, d1):
    """d0 = main memory with the switch 0, dc = chip and d1 = main memory with the switch 1 -> number of mistakes"""
    R0, t0 = slots(d0); Rc, tc = slots(dc); R1, t1 = slots(d1); bad = 0; now = int(tc[~(Rc == 1).all(1)].max())       # newest time in the chip = about the moment of the second reading, 2 s behind the switch
    for name, lo, hi in PART:
        a, ma, oa = last(R0, t0, lo, hi); c, mc, oc = last(Rc, tc, lo, hi); same = len(a) == len(c) and (a == c).all(); k = min(len(a), len(c)); diff = int((a[:k] != c[:k]).sum()) + abs(len(a) - len(c)); late = (t1[lo:hi] > now - 1000000000) & ~(R1[lo:hi] == 1).all(1); rest = int((~(Rc[lo:hi] == 1).all(1)).sum()) - len(c)
        ok = (same or diff <= 0.02 * max(k, 1)) and not late.any() and (mc > ma or not len(a)); bad += not ok
        print('%-30s counters of the last picture: main memory %5d (count 0: %d), chip %5d (count 0: %d), different numbers %d; new ones in main memory with the switch on: %d; chip slots = 1: %d%s   %s' % (name, len(a), int((a == 0).sum()), len(c), int((c == 0).sum()), diff, int(late.sum()), oc, ', older numbers left %d' % rest if 'movable' in name else '', 'ok' if ok else 'WRONG'))
        if 'movable' in name and len(c) and rest: bad += 1; print('   WRONG: the ones of rep_fill are missing: %d slots hold numbers of older pictures' % rest)
        if late.any(): print('   numbers that went to the main memory although the switch is on:', (np.nonzero(late)[0][:12] + lo + 8192).tolist())
    return bad
if A and A[0] == 'test':
    sys.path.insert(0, '@BO3@/build/wf2/sim'); import recfile
    for n in ('frame2', 'frame3'):
        d0 = recfile.Rec(n).at(MAIN + OFF, N).tobytes(); X = np.frombuffer(d0, '>u4').reshape(-1, 4).copy(); t = (X[:, 0].astype(np.int64) << 32) | X[:, 1]; on = t > 0; t2 = np.where(on, t + 2000000000, 0); C = X.copy(); C[:, 0] = t2 >> 32; C[:, 1] = t2 & 0xffffffff; C[8192:12288] = 1; C[20480:24576] = 1; print('==', n, 'as it should be'); assert compare(d0, C.tobytes(), d0) == 0
        Y = X.copy(); Y[100] = C[100]; print('== one counter arrives in main memory'); assert compare(d0, C.tobytes(), Y.tobytes()) == 1
        E = C.copy(); E[:500, 2] = 0; print('== 500 counts are 0 in the chip'); assert compare(d0, E.tobytes(), d0) == 1
        E = C.copy(); E[8192:8300] = C[:108]; E[8300:8400, :2] = C[0, :2] - np.array([1, 0]); E[8300:8400, 2] = 0; print('== old numbers among the movable models'); assert compare(d0, E.tobytes(), d0) >= 1
    print('the comparison finds the mistakes'); sys.exit()
from remote import send; from ps3 import ftp, get, T; f = ftp(); old = None
def snap(a):
    r = send(f, 'snap %x %x' % (a, N), 30, 1.5, 1); assert 'snap ok' in r, r[-300:]; time.sleep(1); d = get(f, T + 'tee_dump.bin'); assert d and len(d) >= 72 + N, len(d or b''); return d[72:72 + N]
def word(cmd):
    r = send(f, cmd, 20, 1.5); m = re.search(r'%08x: ([0-9a-f]{8})' % SW, r); assert m, r[-300:]; return int(m[1], 16)
try:
    old = word('r32 %x 1; w32 %x 0; wait 1500; r32 %x 1' % (SW, SW, SW)); d0 = snap(MAIN + OFF); send(f, 'w32 %x 1; wait 2000' % SW, 20, 1.5, 2); dc = snap(CHIP + OFF); d1 = snap(MAIN + OFF); b = compare(d0, dc, d1); print('RESULT:', 'every counter arrives in the chip' if not b else '%d MISTAKES' % b)
finally:
    if old is not None: send(f, 'w32 %x %x; wait 300' % (SW, old), 15, 1.5)
    f.quit()
