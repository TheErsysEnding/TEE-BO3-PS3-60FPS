"""every place in the game's code that forms the address of one of the four material pointers (any register that holds a constant: lis/addi/ori, also kept over long distances inside a function), and every store that writes the pointer"""
import sys, struct; sys.argv = ['x']; import numpy as np
D = open('@BO3@/input/EBOOT.elf', 'rb').read(); B = 0x10000; N = 0xb00000 // 4; W = np.frombuffer(D, '>u4', N).astype(np.int64)
T = {0x1987148: 'fz', 0x198723c: 'cc', 0x1987244: 'cn', 0x1987140: 'fx', 0x1b8e444: 'cube target'}
sx = lambda v: (v & 0xffff) - ((v & 0x8000) << 1)
hits = {}; reg = {}
for i in range(N):
    x = int(W[i]); op = x >> 26; d, a = x >> 21 & 31, x >> 16 & 31
    if op == 15: reg[d] = ((reg.get(a, None) if a else 0), sx(x) << 16); reg[d] = None if reg[d][0] is None else reg[d][0] + reg[d][1] & 0xffffffff; continue
    if op == 14 and a: v = reg.get(a); reg[d] = None if v is None else v + sx(x) & 0xffffffff; ea = reg[d]
    elif op == 14: reg[d] = sx(x) & 0xffffffff; continue
    elif op == 24: v = reg.get(d); reg[a] = None if v is None else v | x & 0xffff; ea = reg[a]
    elif 32 <= op < 56 or op in (58, 62):
        v = reg.get(a) if a else 0; ea = None if v is None else v + (sx(x) & ~3 if op in (58, 62) else sx(x)) & 0xffffffff
        if op in (32, 34, 40, 42, 58): reg[d] = None
    else:
        ea = None
        if x == 0x4e800020: reg = {}                    # blr: next function
        elif op == 18 and x & 1 or op == 16 and x & 1:
            for r in (0, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12): reg.pop(r, None)
        elif op in (31, 30, 21, 20, 23, 26, 27, 25, 28, 29, 7, 8, 12, 13):
            t = d if op in (7, 8, 12, 13) else a if op in (20, 21, 23, 25, 26, 27, 28, 29, 30) else None
            if op == 31:
                xo = x >> 1 & 1023
                if xo == 444 and d == x >> 11 & 31: reg[a] = reg.get(d); t = None          # mr
                else: reg.pop(d, None); reg.pop(a, None)
            if t is not None: reg.pop(t, None)
    if ea is not None:
        for t in T:
            if ea == t: hits.setdefault(t, []).append((B + 4 * i, {32: 'lwz', 36: 'stw', 14: 'addi', 24: 'ori', 58: 'ld', 62: 'std', 33: 'lwzu', 37: 'stwu'}.get(op, 'op%d' % op)))
ad = np.nonzero(np.isin(np.frombuffer(D, '>u4', len(D) // 4), list(T)))[0]
for t in T: print('%-12s %x' % (T[t], t), ' '.join('%x:%s' % h for h in hits.get(t, [])))
print('addresses as data words at', ['%x' % (B + 4 * int(i)) for i in ad][:20])
