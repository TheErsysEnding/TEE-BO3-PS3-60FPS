"""fxlook.py: why does fxlive refuse?  prints for every material place what the console has there and what the recording had (reads only)"""
import sys, struct, pickle; sys.path[:0] = ['@BO3@/src']; sys.stdout.reconfigure(encoding='utf8', errors='replace'); import numpy as np, collections
D = '@BO3@/build/wf2/fx/'; O = pickle.load(open(D + 'x/live.pkl', 'rb')); B = [(o[2] + 4, o[1]) for o in O if o[-1]]; F = np.memmap('@BO3@/logs/snap/frame2/frame.cmd', np.uint8, 'r'); C = collections.Counter(); shown = 0
from ps3 import ftp, get, T; from remote import send; f = ftp()
try:
    for i in range(0, len(B), 50):
        P = [(a - 20, 32) for a, n in B[i:i + 50]]; a = send(f, 'snap ' + ' '.join('%x %x' % r for r in P), 60, 1.5); assert 'snap ok' in a, a[-300:]; d = get(f, T + 'tee_dump.bin'); o = 64
        if not i: print(len(d), d[:64].hex(' ', 4)); print(d[64:64 + 80].hex(' ', 4))
        for (x, n), (y, name) in zip(P, B[i:i + 50]):
            h = struct.unpack_from('>II', d, o); q = bytes(d[o + 8:o + 40]); w = bytes(F[64 + x - 0x30000000:64 + x - 0x30000000 + 32]); C['head', h == (x, n)] += 1; C['same as in the recording', q == w] += 1; C['name', q[:12] == w[:12]] += 1; C['x', q[16:20].hex()] += 1
            if q != w and shown < 12: shown += 1; print('%x %s\n   now %s\n   rec %s' % (x, name, q.hex(' ', 4), w.hex(' ', 4)))
            o += 8 + n
    for k, v in C.items(): print(k, v)
finally: f.quit()
