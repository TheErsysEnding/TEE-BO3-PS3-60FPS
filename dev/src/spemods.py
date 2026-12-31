"""All job programs of the game (calls of the register function 0x967dec): name, type 0 SPE / 1 PPE / 2 both, PPE function, SPE program (address, size). spemods.py [write]: SPE programs to build/spe"""
import sys; sys.path.insert(0, '@BO3@/src'); _a = sys.argv; sys.argv = ['x']; from strref import *; sys.argv = _a
def mods(reg=0x967dec):
    L = []
    for c in e.calls.get(reg, []):
        R = {}
        for x in range(max(own(c), c - 400), c, 4):
            w = e.u(x); op = w >> 26; d = w >> 21 & 31; r = w >> 16 & 31; i = ((w & 0xffff) ^ 0x8000) - 0x8000
            if op in (14, 15) and r == 0: R[d] = (i << (16 if op == 15 else 0)) & 0xffffffff
            elif op in (12, 13, 14) and r in R: R[d] = (R[r] + i) & 0xffffffff
            elif op == 24 and d in R: R[r] = R[d] | w & 0xffff
        try: n = e.cs(R[4])
        except Exception: n = '?'
        f = R.get(6, 0); L.append((n, R.get(5, -1), e.u(f) if f and e.o(f) else 0, R.get(7, 0), R.get(8, 0), R.get(3, 0), c))
    return L
if __name__ == '__main__':
    for n, t, p, s, z, rec, c in sorted(mods()):
        ok = s and e.f[e.o(s):e.o(s) + 4] == b'\x7fELF'; print('%-34s Typ %d  PPE %-8x SPE %-8x %6d %s  Satz %x' % (n, t, p, s, z, 'ELF' if ok else '-', rec))
        if ok and len(sys.argv) > 1: open('@BO3@/build/spe/%s.elf' % n, 'wb').write(e.f[e.o(s):e.o(s) + z])
