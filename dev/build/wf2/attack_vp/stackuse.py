"""how deep was the stack of the loading thread ('Database', 128 KB) ever used?  In the recorded memory (after the map was loaded with version 19): lowest word that is not zero, and the return addresses that are left there"""
import json, numpy as np, collections
S = '@BO3@/logs/snap/r20c/'; J = json.load(open(S + 'snap.json'))
for r in J['regions']:
    a, n, f, o = int(r[0], 16), *r[1:4]
    if a < 0xd0000000 or a >= 0xd1000000 or n < 0x18000: continue
    import os; p = os.path.normpath(S + f) if not os.path.isabs(f) else f
    m = np.memmap(p, dtype='>u4', mode='r', offset=o, shape=(n // 4,)); w = np.asarray(m); z = np.nonzero(w)[0]
    if not len(z): print('%x +%x: all zero' % (a, n)); continue
    # several stacks can lie in one region (4 KB guard pages in between are separate regions)
    code = [int(x) for x in w[1::2][(w[1::2] >= 0x10200) & (w[1::2] < 0xdc3700) & (w[0::2] == 0) & (w[1::2] & 3 == 0)]] if len(w) % 2 == 0 else []
    load = sum(0x1f0000 <= x < 0x1f8000 or 0x24a000 <= x < 0x24c000 for x in code)
    print('%x..%x (%d KB): lowest word not zero at %x = %d bytes used from the top, %d bytes never used; code addresses %d, of them in the file loader (1f0000..1f8000, 24a000..24c000): %d' % (a, a + n, n >> 10, a + 4 * z[0], n - 4 * z[0], 4 * z[0], len(code), load))
