"""shots.py take name [n=4]         console, frozen scene: n copies of the 3D picture c0f80000 (960x720) -> shots/name.npy
   shots.py cmp a b [...]           PC: the most similar pair of a and b, a with itself, b with itself; the difference x8 as PNG"""
import sys; A = sys.argv[1:]; sys.argv = ['x']; sys.stdout.reconfigure(encoding='utf8', errors='replace'); import numpy as np, os; D = '@BO3@/build/wf2/lead/shots/'; os.makedirs(D, exist_ok=True)
if A[0] == 'take':
    sys.path.insert(0, '@BO3@/src'); import time; from remote import send; from ps3 import ftp, get, T; f = ftp(); P = []
    try:
        for k in range(int(A[2]) if len(A) > 2 else 4): a = send(f, 'wait 300; snap c0f80000 2d0000', 40, 1.5, 1.5); assert 'snap ok' in a, a; time.sleep(1); d = get(f, T + 'tee_dump.bin'); P.append(np.frombuffer(d[-0x2d0000:], np.uint8).reshape(720, 1024, 4)[:, :960])
    finally: f.quit()
    np.save(D + A[1] + '.npy', np.array(P)); print(A[1], len(P), 'Bilder')
else:
    from PIL import Image; Q = {n: np.load(D + n + '.npy').astype(np.int16) for n in A[1:]}; b = A[1]
    def best(x, y):
        L = [((np.abs(Q[x][i] - Q[y][j]).max(2) > 2).sum(), i, j) for i in range(len(Q[x])) for j in range(len(Q[y])) if x != y or i < j]; return min(L)
    for n in A[1:]:
        for x, y in ((n, n),) if n == b else ((n, n), (b, n)):
            _, i, j = best(x, y); d = np.abs(Q[x][i] - Q[y][j]).max(2); print('%-22s max %3d  > 0: %6d  > 1: %6d  > 2: %6d  > 8: %5d' % ('%s %d / %s %d' % (x, i, y, j), d.max(), *((d > t).sum() for t in (0, 1, 2, 8))))
            if x != y: Image.fromarray(np.clip(d * 8, 0, 255).astype(np.uint8)).save(D + '%s_%s.png' % (x, y))
    Image.fromarray(Q[b][best(b, b)[1]][:, :, 1:4].astype(np.uint8)).save(D + b + '.png')
