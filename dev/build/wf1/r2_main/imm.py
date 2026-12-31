"""imm.py value [value ...]: code that makes the constant (lis+ori / lis+addi) or uses offset"""
import sys; sys.path.insert(0, '@BO3@/src'); sys.stdout.reconfigure(encoding='utf8', errors='replace')
from xref import W, B
from strref import own
for v in sys.argv[1:]:
    v = int(v, 16); hi, lo = v >> 16, v & 0xffff; out = []
    for i, w in enumerate(W):
        if w >> 26 == 15 and not w >> 16 & 31 and (w & 0xffff) in (hi, (v + 0x8000) >> 16):
            d = w >> 21 & 31
            for j in range(i + 1, min(i + 60, len(W))):
                x = W[j]; op = x >> 26
                if op == 24 and (x >> 21 & 31) == d and (x & 0xffff) == lo and (w & 0xffff) == hi: out.append((B + j * 4, own(B + j * 4) or 0)); break
                if op in (12, 14) and (x >> 16 & 31) == d and (x & 0xffff) == lo and (w & 0xffff) == (v + 0x8000) >> 16: out.append((B + j * 4, own(B + j * 4) or 0)); break
                if op == 15 and (x >> 21 & 31) == d: break
    print('%x:' % v, ' '.join('%x(in %x)' % x for x in out))
