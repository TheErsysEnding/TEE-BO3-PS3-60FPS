"""Pixel comparison in the frozen scene: zcpic.py variant [variant ...]   base first, then each variant, then base again"""
import sys; sys.path.insert(0, '@BO3@/src'); sys.stdout.reconfigure(encoding='utf8', errors='replace', line_buffering=True)
from zcx import *; from still import *
B = {0: (0x23b0000, 5120, 1280, 1080)}
def grab(f, v):
    P = [p for x in v.split('+') for p in var(x)]; q = still(f, 'zc_' + v, B, 'gpu 1; ' + ''.join('code %x %x; ' % p for p in P) + 'wait 600; ')[0]
    if P: a = send(f, ''.join('code %x %x; ' % (a, old(a)) for a, w in reversed(P)) + 'wait 100', 20, 1.5); assert a.count('kernel 00000000') == len(P), a
    return np.asarray(Image.open(q).convert('RGB')).astype(int)
if __name__ == '__main__':
    f = ftp(); b = grab(f, 'base')
    for v in sys.argv[1:] + ['base']:
        c = grab(f, v); d = np.abs(c - b).max(2); ys, xs = np.where(d > 24); print('%-12s verschiedene Pixel >8: %6d  >24: %6d  groesste Abweichung %d  Bereich %s' % (v, (d > 8).sum(), (d > 24).sum(), d.max(), (xs.min(), ys.min(), xs.max(), ys.max()) if len(xs) else '-'))
    f.quit()
