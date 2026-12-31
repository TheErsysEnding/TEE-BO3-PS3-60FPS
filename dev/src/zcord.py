"""Pixel comparison of "figures first + new limits" with the original in the frozen scene (pause menu open)"""
import sys, subprocess; sys.path.insert(0, '@BO3@/src'); sys.stdout.reconfigure(encoding='utf8', errors='replace', line_buffering=True)
from zcpic import *; from order import SWAP; import ldfile
def order(f, on): a = ldfile.load(f, [ldfile.words(x, n if on else o) for x, o, n in SWAP]); assert ' 0 bad' in a, a
def cmp(n, c, b): d = np.abs(c - b).max(2); d[:120, :110] = 0; ys, xs = np.where(d > 8); print('%-26s verschiedene Pixel >3: %6d  >8: %6d  >24: %6d  groesste Abweichung %d  Bereich %s' % (n, (d > 3).sum(), (d > 8).sum(), (d > 24).sum(), d.max(), (int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())) if len(xs) else '-'))
if __name__ == '__main__':
    f = ftp(); order(f, 0); b = grab(f, 'base'); cmp('Original nochmal', grab(f, 'base'), b)
    for v in sys.argv[1:] or ['a0_ffffb20_100']: cmp('Grenzen ' + v, grab(f, v), b)
    order(f, 1); cmp('Figuren zuerst, alte Grenzen', grab(f, 'base'), b)
    for v in sys.argv[1:] or ['a0_ffffb20_100']: cmp('Figuren zuerst + ' + v, grab(f, v), b)
    order(f, 0); f.quit()
