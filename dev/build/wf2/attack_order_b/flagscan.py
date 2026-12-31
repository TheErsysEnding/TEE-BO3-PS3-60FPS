"""flagscan.py snap...: every XSurface in main memory (found by its form: scale, counts, pointer to its buffers) and its flags: rigid and skinned ones"""
import sys; ARG = sys.argv[1:]; sys.path.insert(0, '@BO3@/build/wf2/attack_order_b'); from fig import *; import collections
for name in ARG:
    m = snap.S(name); C = collections.Counter(); ex = {}
    for lo, hi in ((0x30000000, 0x3b000000),):
        for a in range(lo, hi, 0x400000):
            try: w = np.asarray(m.arr(a, 0x100000 + 28)).astype(np.uint32)
            except Exception as e: continue
            i = np.arange(0, 0x100000, 4); fl = w[i + 5]; n = w[i + 6]; b = w[i + 12]; sc = w[i + 3]; ok = (b >= 0x30000000) & (b < 0x3b000000) & (b & 15 == 0) & (sc >> 23 >= 100) & (sc >> 23 <= 135) & (sc & 0x7fffff == 0) & (n >> 16 > 2) & (n & 0xffff > 0) & (fl & 3 > 0)
            for k in np.nonzero(ok)[0]:
                f = int(fl[k]); C[f & 0xffffff] += 1; ex.setdefault(f & 0xffffff, hex(a + 16 * k))
    print(name, 'surfaces', sum(C.values())); 
    for f, c in sorted(C.items(), key=lambda t: -t[1]): print('   flags %06x' % f, 'skinned' if f & 0x80 else 'rigid', c, 'positions from the other place' if f & 0x100 else '', ex[f])
