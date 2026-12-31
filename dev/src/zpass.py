"""Pixels that passed the depth test in every drawing step of one picture (the counter of the chip is on in this game, its value stands beside each time stamp).
zpass.py name ["commands before"] ["commands after"]     needs the measuring EBOOT with plugin"""
import sys, struct, json; sys.path.insert(0, '@BO3@/src'); sys.stdout.reconfigure(encoding='utf8', errors='replace')
from ps3 import *; from remote import send
N = [n for a, n in json.load(open('@BO3@/src/bo3zm107g.json'))['gpu']]; ng = len(N); SL = 4; L = '@BO3@/logs/zm6/'
def read(f, pre=''):
    a = send(f, 'gpu 1; ' + pre + 'wait 400; snap 39d1e800 %x' % (16 * 2 * ng * SL), 40, 1.5); assert 'snap ok' in a, a
    d = get(f, T + 'tee_dump.bin'); return d
def table(d):
    h = struct.unpack_from('>16I', d); base, slot = h[14], h[15]; r = d[72:]; O = {}
    for back in (1, 2):                                                   # last picture; the one before for comparison
        s = (slot - back) % SL; V = [struct.unpack_from('>QII', r, 16 * (s * 2 * ng + k)) for k in range(2 * ng)]
        for i in range(ng):
            a, b = V[2 * i], V[2 * i + 1]
            if a[0] and b[0]: O.setdefault(i, []).append(((b[0] - a[0]) / 1e6, (b[1] - a[1]) & 0xffffffff))
    return O
if __name__ == '__main__':
    f = ftp(); d = read(f, sys.argv[2] + '; ' if len(sys.argv) > 2 else ''); open(L + sys.argv[1] + '.zp', 'wb').write(d)
    if len(sys.argv) > 3: send(f, sys.argv[3], 20, 1.5)
    f.quit(); O = table(d); print('Schritt                               ms   Pixel durch   Zyklen*24 je Pixel')
    for i, v in sorted(O.items()): print('%2d %-28s' % (i, N[i]), '  '.join('%7.3f %9d %6.0f' % (t, p, t * 500e3 * 24 / p if p else 0) for t, p in v))
