from pm import *
import glob
for sn in ('r20', 'fire', 'r20c'):
    J = json.load(open(L + 'snap/%s/snap.json' % sn)); R = [(int(a, 16), n, f, o) for a, n, f, o in J['regions']]
    for a, n, f, o in R:
        if a <= 0x39d1e800 < a + n:
            p = os.path.normpath(L + 'snap/%s/' % sn + f); d = np.memmap(p, np.uint8, 'r'); q = np.frombuffer(bytes(d[o + 0x39d1e800 - a:o + 0x39d1e800 - a + 16 * 384]), '>u8').reshape(4, 48, 2, 2)[:, :, :, 0].astype(np.int64)
            for s in range(4):
                t = q[s]; k = [(NAMES[i], (t[i, 1] - t[i, 0]) / 1e6) for i in range(48) if t[i, 0] and t[i, 1] > t[i, 0]]; print(sn, s, ' '.join('%s %.3f' % (x[0][:14], x[1]) for x in k))
