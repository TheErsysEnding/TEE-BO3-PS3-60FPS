"""FOR THE LEADING SESSION (talks to the console, about 20 s per state and round): is the picture the same?  pic3d.py rounds "name=commands" "name=commands" ...
   cd @BO3@/src ; python freeze.py 0 && python ../build/wf2/post/pic3d.py 2 "alt=w32 2c9ea40 1" "neu=w32 2c9ea40 0" ; python freeze.py off
Takes the finished 3D picture (960x720 at c0f80000: after glow, colour correction and edge smoothing, without HUD and menu) of the frozen scene in every state, the states in turns, three pictures each time, and prints for
every pair of states how many pixels differ by more than 0, 1, 2 and 8 of 255 (best pair of the pictures).  The pair of a state with itself shows what moves on its own.  Commas in the commands become semicolons.
At the end the commands of the LAST state are sent again.  The pictures: build/wf2/post/res/pic3d.npz"""
import sys, re, time; ARG = sys.argv[1:]; sys.path.insert(0, '@BO3@/src'); sys.argv = ['x']; sys.stdout.reconfigure(encoding='utf8', errors='replace', line_buffering=True)
import numpy as np
def shot(f):
    a = send(f, 'wait 300; snap c0f80000 2d0000', 40, 1.5, 1.5); assert 'snap ok' in a, a; time.sleep(1); d = get(f, T + 'tee_dump.bin'); return np.frombuffer(d[-0x2d0000:], np.uint8).reshape(720, 1024, 4)[:, :960, 1:].astype(np.int16)
def compare(P):
    """P = {(state, round): [pictures]}; the best pair of pictures counts"""
    K = list(P)
    for i, x in enumerate(K):
        for y in K[i + 1:]:
            d = min((np.abs(a - b).max(2) for a in P[x] for b in P[y]), key=lambda z: int((z > 0).sum())); n = [int((d > t).sum()) for t in (0, 1, 2, 8)]
            print('%-12s / %-12s largest %3d   > 0: %6d (%.2f %%)   > 1: %6d   > 2: %6d   > 8: %5d' % ('%s %d' % x, '%s %d' % y, d.max(), n[0], n[0] / 6912, *n[1:]))
if __name__ == '__main__':
    from remote import send; from ps3 import ftp, get, T
    N = int(ARG[0]); V = [(a.split('=', 1)[0], a.split('=', 1)[1].replace(',', '; ')) for a in ARG[1:]]; f = ftp(); P = {}
    try:
        for r in range(N):
            for n, c in V: send(f, c + '; wait 700', 20, 1.5); P[n, r] = [shot(f) for _ in range(3)]
    finally: print(send(f, V[-1][1] + '; wait 300', 15, 1.5).strip()[-60:]); f.quit()
    np.savez_compressed('@BO3@/build/wf2/post/res/pic3d.npz', **{'%s_%d' % k: np.array(v, np.uint8) for k, v in P.items()}); compare(P)
