"""rng.py lo hi [lo hi ...]: all code that forms an address in [lo,hi) (lis+offset), with the function"""
import sys; sys.path.insert(0, '@BO3@/src'); sys.stdout.reconfigure(encoding='utf8', errors='replace')
import struct
from xref import W, B, D
from strref import own
def refs(lo, hi, dist=48):
    out = set(); H = set(range(((lo - 0x8000) >> 16), ((hi + 0x8000) >> 16) + 1))
    for i, w in enumerate(W):
        if w >> 26 == 15 and not w >> 16 & 31 and w & 0xffff in H:
            regs = {w >> 21 & 31: (w & 0xffff) << 16}
            for j in range(i + 1, min(i + dist, len(W))):
                x = W[j]; op = x >> 26; d, s = x >> 21 & 31, x >> 16 & 31; im = (x & 0xffff) - (0x10000 if x & 0x8000 else 0)
                if s in regs and (op in (12, 14) or 32 <= op < 56 or op in (58, 62)):
                    ea = regs[s] + (im & ~3 if op in (58, 62) else im)
                    if lo <= ea < hi: out.add((B + j * 4, op, ea))
                    if op in (12, 14): regs[d] = ea; continue
                if op == 24 and d in regs:
                    ea = regs[d] | x & 0xffff
                    if lo <= ea < hi and x & 0xffff: out.add((B + j * 4, op, ea))
                    regs[s] = ea; continue
                if x == 0x4e800020 or op == 18 and not x & 1: break
                if op == 15 and d in regs: del regs[d]
                elif 32 <= op < 36 or op in (40, 42, 58): regs.pop(d, None)
                if op == 31 and x >> 1 & 1023 in (444,) and d in regs: regs[s] = regs[d]
    return sorted(out)
N = {12: 'addic', 14: 'addi', 24: 'ori', 32: 'lwz', 34: 'lbz', 36: 'stw', 38: 'stb', 40: 'lhz', 44: 'sth', 48: 'lfs', 52: 'stfs', 58: 'ld', 62: 'std'}
if __name__ == '__main__':
    A = [int(x, 16) for x in sys.argv[1:]]
    for lo, hi in zip(A[::2], A[1::2]):
        print('== %x..%x' % (lo, hi))
        for a, op, ea in refs(lo, hi): print('%x in %x  %s %x' % (a, own(a) or 0, N.get(op, 'op%d' % op), ea))
        for k in range(lo & ~3, hi, 4):
            p = struct.pack('>I', k); i = D.find(p)
            while i >= 0:
                if i % 4 == 0: print('  word %x in the file at %x' % (k, i + 0x10000 if i < 0xdb36cc else 0xdd0000 + i - 0xdc0000))
                i = D.find(p, i + 1)
