"""Finds code that uses an address: xref.py addr [range]   (lis + 16 bit offset within 24 instructions; also words in the data)"""
import sys, struct; sys.stdout.reconfigure(encoding='utf8', errors='replace')
D = open('@BO3@/input/EBOOT.elf', 'rb').read(); B = 0x10000; N = 0xdb36cc // 4; W = struct.unpack('>%dI' % N, D[:N * 4])
def xref(a, r=4, dist=40):
    out = []; hi = {((a + k) + 0x8000) >> 16 for k in (0, r)} | {(a + k) >> 16 for k in (0, r)}
    for i, w in enumerate(W):
        if w >> 26 == 15 and not w >> 16 & 31 and w & 0xffff in hi:                       # lis rD,hi
            regs = {w >> 21 & 31: (w & 0xffff) << 16}
            for j in range(i + 1, min(i + dist, N)):
                x = W[j]; op = x >> 26; d, s = x >> 21 & 31, x >> 16 & 31; im = (x & 0xffff) - (0x10000 if x & 0x8000 else 0)
                if s in regs and (op in (12, 14) or 32 <= op < 56 or op in (58, 62)):
                    ea = regs[s] + (im & ~3 if op in (58, 62) else im)
                    if a <= ea < a + r: out.append((B + j * 4, 'addi' if op in (12, 14) else 'lw' if op in (32, 33) else 'stw' if op in (36, 37) else 'op%d' % op, ea))
                    if op in (12, 14): regs[d] = ea; continue
                if op == 24 and d in regs:                                               # ori rA,rS,imm
                    if d == s or True:
                        ea = regs[d] | x & 0xffff
                        if a <= ea < a + r and x & 0xffff: out.append((B + j * 4, 'ori', ea))
                        regs[s] = ea
                    continue
                if op == 18 and not x & 1 or x == 0x4e800020: break
                if op == 15 and d in regs: del regs[d]
                elif 32 <= op < 36 or op in (40, 42, 58): regs.pop(d, None)
    return sorted(set(out))
if __name__ == '__main__':
    a = int(sys.argv[1], 16); r = int(sys.argv[2], 16) if len(sys.argv) > 2 else 4
    for q in xref(a, r): print('%x %s %x' % q)
    k = struct.pack('>I', a); i = D.find(k)
    while i >= 0: print('Wort in Datei %x' % i); i = D.find(k, i + 1)
