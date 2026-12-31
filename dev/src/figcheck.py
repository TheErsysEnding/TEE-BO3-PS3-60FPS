"""Compares pictures with the faster figures (figload.py on first): figcheck.py name [pause 0/1]
pause 1: the match stands still in the pause menu, so both pictures must be the same"""
import sys, time; sys.path.insert(0, '@BO3@/src'); sys.stdout.reconfigure(encoding='utf8', errors='replace', line_buffering=True)
from ps3 import *; from remote import send, picture; import numpy as np; from PIL import Image, ImageChops
S = '@BO3@/logs/shots/'; ON = 'w32 1cc57fc 32a20000; w32 1cc5874 32a50000; '; OFF = 'w32 1cc57fc b81e80; w32 1cc5874 bc8280; '
def take(f, n, pre, wait=700): a = send(f, pre + 'wait %d; shot' % wait, 30, 2); time.sleep(1.5); p = picture(f, n); return np.asarray(Image.open(p).convert('RGB'), int)
def diff(a, b): d = np.abs(a - b).max(axis=2); return 'groesster Unterschied %d, Mittel %.3f, Punkte ueber 12: %.2f %%' % (d.max(), d.mean(), 100 * (d > 12).mean())
if __name__ == '__main__':
    n = sys.argv[1]; pause = len(sys.argv) > 2 and sys.argv[2] == '1'; f = ftp()
    if pause: send(f, 'pad 150 0008; wait 2500', 20, 1.5)
    P = {k: take(f, '%s_%s' % (n, k), w) for k, w in (('alt1', OFF), ('alt2', ''), ('neu1', ON), ('neu2', ''), ('alt3', OFF))}
    for a, b in (('alt1', 'alt2'), ('alt2', 'neu1'), ('neu1', 'neu2'), ('neu2', 'alt3'), ('alt1', 'alt3')): print(a, b, diff(P[a], P[b]))
    d = np.clip(np.abs(P['alt2'] - P['neu1']) * 4, 0, 255).astype(np.uint8); w = Image.new('RGB', (1280, 720)); w.paste(Image.fromarray(P['alt2'].astype(np.uint8)), (0, 0)); w.paste(Image.fromarray(P['neu1'].astype(np.uint8)), (640, 0)); w.paste(Image.fromarray(d), (0, 360)); w.paste(Image.fromarray(P['alt3'].astype(np.uint8)), (640, 360)); w.save(S + n + '_vergleich.png'); print(S + n + '_vergleich.png')
    if pause: send(f, 'pad 150 0008; wait 500', 20, 1.5)
    f.quit()
