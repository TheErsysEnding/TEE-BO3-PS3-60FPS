"""Original against "figures first + new limits" at many places of the level, scene frozen each time: time per picture and pixel comparison.  zcviews.py name"""
import sys; sys.path.insert(0, '@BO3@/src'); sys.stdout.reconfigure(encoding='utf8', errors='replace', line_buffering=True)
from zcpic import *; from zcset import put
PL = [(857, -5331, 128, 0), (857, -5331, 128, 90), (857, -5331, 128, 180), (857, -5331, 128, 270), (1893, -5061, 170, 0), (2542, -4354, 175, 200), (3067, -5684, 140, 45), (1616, -9056, 580, 90), (5157, -3688, 205, 0), (6165, -4467, 250, 180), (1622, -2864, 270, 270), (2594, -3610, -400, 90), (2128, -1805, 260, 200), (1086, -5827, 170, 60)]
def shot(f, n): return np.asarray(Image.open(still(f, n, B, 'gpu 1; wait 500; ')[0]).convert('RGB')).astype(int)
if __name__ == '__main__':
    f = ftp(); name = sys.argv[1]; print('%-28s%10s%10s%8s   %s' % ('Ort, Blick', 'Original', 'neu', 'ms', 'verschiedene Pixel (>8, >24)   Zeit je Schritt vorher/nachher'))
    for k, (x, y, z, a) in enumerate(PL if len(sys.argv) < 3 else [PL[int(i)] for i in sys.argv[2:]]):
        put(f, 0, 0); send(f, 'tp %d %d %d 0 %d; wait 3500; tp %d %d %d 0 %d; wait 700; pad 150 0008; wait 2500' % (x, y, z, a, x, y, z, a), 30, 1.5)
        b = shot(f, '%s_%d_a' % (name, k)); t0 = table(read(f)); put(f, 1, 1); c = shot(f, '%s_%d_b' % (name, k)); t1 = table(read(f)); put(f, 0, 0); send(f, 'pad 150 0008; wait 500', 20, 1.5)
        d = np.abs(c - b).max(2); d[:120, :110] = 0; g = lambda t, i: t[i][0][0] if i in t else 0
        print('%-28s%10.2f%10.2f%8.2f   %6d %6d   %s' % ((x, y, z, a), g(t0, 1), g(t1, 1), g(t1, 1) - g(t0, 1), (d > 8).sum(), (d > 24).sum(), ' '.join('%s %.2f/%.2f' % (n, g(t0, i), g(t1, j)) for n, i, j in (('Waende', 15, 17), ('Modelle', 16, 16), ('Figuren', 17, 15), ('Lichtkarte', 18, 18), ('Durchsichtig', 31, 31), ('Effekte', 36, 36)))))
    f.quit()
