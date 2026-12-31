# (A) all copies of the kernel function 2458 and everything that can point at it
import sys, struct; sys.path.insert(0,'@BO3@/src')
from elfppc import Elf
for fn in ('@BO3@/build/patch/zm_all10.elf','@BO3@/build/patch/zm_t36s.elf'):
    e = Elf(fn); f = e.f
    o0 = e.o(0xb0a100)
    img = f[o0:o0+0x1dc0]
    body = img[0x2458-0xa00:0x2514-0xa00]
    print(fn, 'segments', [(hex(p[0]),hex(p[3]),hex(p[5]),hex(p[6])) for p in e.ph])
    # copies of the function (first 0x60 bytes), of its characteristic 8-instruction core
    for name, pat in (('whole', body), ('core getllar..or', img[0x24b0-0xa00:0x24e0-0xa00]), ('head', img[0x2458-0xa00:0x2478-0xa00]), ('kernel start', img[0x60:0xa0])):
        p = -1; L = []
        while True:
            p = f.find(pat, p+1)
            if p < 0: break
            a = None
            for q in e.ph:
                if q[2] <= p < q[2]+q[5]: a = q[3] + p - q[2]; break
            L.append((hex(p), hex(a) if a is not None else None))
        print('  ', name, len(L), L[:20])
    # getllar + putllc pairs in all SPE images are counted elsewhere
    w = struct.unpack('>%dI' % (len(img)//4), img)
    # branches in the kernel to 2458..2514
    for i, x in enumerate(w):
        pc = 0xa00 + 4*i
        op9 = x >> 23
        if op9 in (0x64,0x66,0x42,0x40,0x46,0x44):  # br brsl brnz brz brhnz brhz
            t = (pc + ((((x >> 7) & 0xffff) ^ 0x8000) - 0x8000)*4) & 0x3ffff
            if 0x2458 <= t < 0x2514: print('   branch', hex(pc), hex(x), '->', hex(t))
        if op9 in (0x60,0x62):
            t = ((x >> 7) & 0xffff)*4 & 0x3ffff
            if 0x2458 <= t < 0x2514: print('   abs branch', hex(pc), hex(x), '->', hex(t))
        if x >> 25 == 0x21:
            t = (x >> 7) & 0x3ffff
            if 0x2458 <= t < 0x2518: print('   ila', hex(pc), hex(x), hex(t))
        if op9 in (0x81,0x83,0x82):
            t = ((x >> 7) & 0xffff)
            if 0x2458 <= t < 0x2518: print('   il', hex(pc), hex(x), hex(t))
        if 0x2458 <= x < 0x2518: print('   word', hex(pc), hex(x))
        if (x >> 25) in (0x08,0x09):  # hbra/hbrr: 0001000 / 0001001
            r0h = (x >> 23) & 3; r0l = x & 0x7f; ro = ((r0h << 7 | r0l) ^ 0x100) - 0x100
            i16 = (((x >> 7) & 0xffff) ^ 0x8000) - 0x8000
            bra = pc + ro*4; tgt = (pc + i16*4) if (x >> 25) == 9 else i16*4
            if 0x2458 <= bra < 0x2518 or 0x2458 <= (tgt & 0x3ffff) < 0x2518: print('   hint', hex(pc), 'branch at', hex(bra), 'target', hex(tgt & 0x3ffff))
