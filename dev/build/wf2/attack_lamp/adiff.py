"""adiff.py: words of the assets (30000000 to 39f00000) that differ between the two snapshots (minutes apart), by region"""
import os; os.environ['OPENBLAS_NUM_THREADS'] = '1'
import numpy as np, collections
F = {s: np.memmap('@BO3@/logs/snap/%s/mem.bin' % s, dtype='>u4', mode='r', offset=52232288, shape=(166723584 // 4,)) for s in ('r20', 'fire')}
R = []; 
for k in range(0, 166723584 // 4, 1 << 18):
    a = F['r20'][k:k + (1 << 18)]; b = F['fire'][k:k + (1 << 18)]; z = np.nonzero(a != b)[0]
    if len(z): R.append(z + k)
z = np.concatenate(R); np.save('dep/adiff.npy', z.astype(np.uint32)); ad = 0x30000000 + 4 * z.astype(np.int64); print(len(ad), 'words differ')
c = collections.Counter((ad >> 16).tolist()); L = sorted(c.items()); out = []; s = None
for p, n in L:
    if s and p == s[1] + 1 and (n > 200) == (s[3] > 200): s[1] = p; s[2] += n; s[3] = n
    else: s = [p, p, n, n]; out.append(s)
print(' '.join('%x-%x:%d' % (x[0], x[1], x[2]) for x in out)[:6000])
