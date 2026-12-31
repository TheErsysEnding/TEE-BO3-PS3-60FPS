"""tstamp.py rec [rec ...]: chip time per step out of the time stamps inside complete recordings (logs/snap/<rec>/frame.cmd made with gpu 1); median of the four report slots, ms"""
import struct, json, sys; sys.stdout.reconfigure(encoding='utf8', errors='replace'); BASE = 7808
NAMES = dict((i, n) for i, (a, n) in enumerate(json.load(open('@BO3@/src/bo3zm107g.json'))['gpu']))
def rd(name):
    f = open('@BO3@/logs/snap/%s/frame.cmd' % name, 'rb'); D = {}
    for s in range(48):
        L = []
        for k in range(4):
            f.seek(72 + 0x9d00000 + 16 * (BASE + k * 96 + 2 * s)); b = f.read(32); d = struct.unpack_from('>Q', b, 16)[0] - struct.unpack_from('>Q', b, 0)[0]
            if 0 < d < 5e7: L.append(d / 1e6)
        if L: D[s] = sorted(L)[len(L) // 2]
    return D
R = {n: rd(n) for n in sys.argv[1:]}; print('%-4s %-26s' % ('Nr', 'Schritt') + ''.join('%10s' % n for n in R))
for s in range(48):
    v = [d.get(s, 0) for d in R.values()]
    if max(v) > .01: print('%-4d %-26s' % (s, NAMES.get(s, '?')[:26]) + ''.join('%10.3f' % x for x in v))
