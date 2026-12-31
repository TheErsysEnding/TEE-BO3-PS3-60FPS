"""vpfind.py: places of the main program that write the registers 0a20 (viewport offset/scale), 0a00 (viewport), 08c0 (scissor), 1834 (front side), 1d88 / 02b8: as an immediate of the command word"""
import sys, struct; sys.path.insert(0, '@BO3@/src'); from xref import W, B, D; from strref import own
WANT = {0x0a20: 'viewport offset/scale', 0x0a00: 'viewport', 0x08c0: 'scissor', 0x1834: 'front side', 0x02b8: 'window offset', 0x1830: 'cull side', 0x183c: 'cull on'}
for i, w in enumerate(W):
    op = w >> 26; im = w & 0xffff
    if op in (24, 14, 12, 13) and im in WANT:
        # upper half in the last 12 instructions or the next 3
        r = [W[j] >> 26 == 15 and (W[j] >> 16 & 31) == 0 and (W[j] & 0xffff) in (0x4, 0x8, 0xc, 0x10, 0x20, 0x24) for j in range(max(0, i - 14), min(len(W), i + 4))]
        if any(r): print('%x in %x: %s' % (B + 4 * i, own(B + 4 * i) or 0, WANT[im]))
