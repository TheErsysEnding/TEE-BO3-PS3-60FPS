"""fxshot.py name [cmdOld cmdNew]: the 3D picture (960x720, chip memory c0f80000) of the frozen scene with the old and the new programs, compared bit by bit; PNG files + difference x8 in build/wf2/fx/shots, all pictures in name_all.npy.
Default commands: mcall d2e000 0 / mcall d2e000 1 (fpx.py).  The chip can be at any place of a picture when the copy is made (sometimes the effects are not drawn yet: seen 22:09), so pictures are taken alternately
until two of the old and two of the new programs show the same stage; compared are the most similar pairs."""
import sys; sys.path.insert(0, '@BO3@/src'); A = sys.argv[1:]; sys.argv = ['x']; sys.stdout.reconfigure(encoding='utf8', errors='replace')
import time, numpy as np; from PIL import Image; from remote import send; from ps3 import ftp, get, T
n = A[0]; C = A[1:3] if len(A) > 2 else ['mcall d2e000 0', 'mcall d2e000 1']; f = ftp(); P = []; K = []; D = '@BO3@/build/wf2/fx/shots/'
df = lambda i, j: np.abs(P[i] - P[j]).max(2)
def best(a, b):
    """most similar pair (picture of variant a, picture of variant b)"""
    L = [((df(i, j) > 2).sum(), i, j) for i in range(len(P)) for j in range(len(P)) if K[i] == a and K[j] == b and (i < j if a == b else True)]; return min(L) if L else (10 ** 9, 0, 0)
try:
    for r in range(6):
        for k in (0, 1):
            a = send(f, C[k] + '; wait 700; snap c0f80000 2d0000', 40, 1.5, 1.5); assert 'snap ok' in a, a; time.sleep(1); d = get(f, T + 'tee_dump.bin'); P.append(np.frombuffer(d[-0x2d0000:], np.uint8).reshape(720, 1024, 4)[:, :960].astype(np.int16)); K.append(k)
        if r and best(0, 0)[0] < 9000 and best(1, 1)[0] < 9000 and best(0, 1)[0] < 9000: break
    send(f, C[0] + '; wait 300', 10, 1)
finally: f.quit()
print('%s: %d Bilder' % (n, len(P)))
for t, a, b in (('alt/alt', 0, 0), ('neu/neu', 1, 1), ('alt/neu', 0, 1)):
    _, i, j = best(a, b); q = df(i, j); print('%-8s Bilder %d %d: max %3d, Pixel > 0: %6d, > 2: %6d, > 8: %6d, > 24: %6d von %d' % (t, i, j, q.max(), (q > 0).sum(), (q > 2).sum(), (q > 8).sum(), (q > 24).sum(), q.size), flush=True)
np.save(D + n + '_all.npy', np.array(P, np.uint8)); im = lambda a: Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)[:, :, 1:4]); im(P[i]).save(D + n + '_alt.png'); im(P[j]).save(D + n + '_neu.png'); im(np.abs(P[i] - P[j]) * 8).save(D + n + '_diff.png')
y, x = np.nonzero(q > 2); print('Unterschiede > 2 je Feld von 60x60 Pixeln (Zeile, Spalte, Anzahl):', [(int(a), int(b), int(c)) for (a, b), c in np.ndenumerate(np.histogram2d(y, x, bins=[range(0, 721, 60), range(0, 961, 60)])[0]) if c > 20] if len(x) else 'keine'); print(D + n + '_*.png')
