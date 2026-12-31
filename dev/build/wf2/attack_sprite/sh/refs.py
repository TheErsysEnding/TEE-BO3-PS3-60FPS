"""refs.py addr ...: places in the main program that build this address (lis + addic/addi/lwz/stw ... in the same function, simple forward tracking)"""
import struct, sys
E = open('@BO3@/input/EBOOT.elf', 'rb').read(); T = [int(a, 16) for a in sys.argv[1:]]; W = struct.unpack('>%dI' % (0xa40000 // 4), E[0:0xa40000]); H = {}; O = {t: [] for t in T}
for i, w in enumerate(W):
    a = 0x10000 + 4 * i; op = w >> 26; rt = w >> 21 & 31; ra = w >> 16 & 31; im = w & 0xffff; s = im - 0x10000 if im & 0x8000 else im
    if op == 15 and ra == 0: H[rt] = (s << 16) & 0xffffffff
    elif op in (14, 12, 13) and ra in H:
        v = (H[ra] + s) & 0xffffffff
        if v in O: O[v].append((a, 'addr r%d' % rt))
        if rt != ra or True: H[rt] = v
    elif op in range(32, 56) and ra in H:
        v = (H[ra] + s) & 0xffffffff
        if v in O: O[v].append((a, ('lwz lwzu lbz lbzu stw stwu stb stbu lhz lhzu lha lhau sth sthu lmw stmw lfs lfsu lfd lfdu stfs stfsu stfd stfdu'.split() + ['?'] * 9)[op - 32]))
        if op in (32, 34, 40, 42): H.pop(rt, None)
    elif op == 18 and not w & 1 or w == 0x4e800020: H = {} if w == 0x4e800020 else H
    elif op == 31 or op == 21 or op == 24 or op == 30: H.pop(rt if op == 31 else ra, None)
    elif op in (58,): H.pop(rt, None)
    if op == 18 and w & 1:
        for r in list(H):
            if r < 13: H.pop(r)
for t in T: print('%x:' % t, ', '.join('%x %s' % x for x in O[t]))
