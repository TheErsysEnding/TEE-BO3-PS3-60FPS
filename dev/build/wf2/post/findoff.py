"""findoff.py off[,off..] [build]: every load / store of the code with this displacement (decimal), with the function it is in"""
import sys, struct, mmap; O = [int(x, 0) for x in sys.argv[1].split(',')]; b = sys.argv[2] if len(sys.argv) > 2 else 'bo3zm19s'
E = open('@BO3@/build/%s.elf' % b, 'rb').read(); ph = struct.unpack_from('>Q', E, 32)[0]
import numpy as np
for i in range(6):
    t, fl, o, v, pa, fz, ms, al = struct.unpack_from('>2I6Q', E, ph + 56 * i)
    if t == 1 and fl & 1:
        w = np.frombuffer(E, '>u4', fz // 4, o).astype(np.uint32); op = w >> 26
        for off in O:
            for k in np.nonzero(((op == 32) | (op == 36) | (op == 58) | (op == 62) | (op == 14) | (op == 12) | (op == 40) | (op == 34) | (op == 38)) & ((w & 0xfffc) == (off & 0xfffc)) & ((op >= 58) | ((w & 3) == (off & 3))))[0]:
                a = v + 4 * int(k); x = int(w[k]); n = {32: 'lwz', 36: 'stw', 58: 'ld', 62: 'std', 14: 'addi', 12: 'addic', 40: 'lhz', 34: 'lbz', 38: 'stb'}[x >> 26]
                j = int(k)
                while j > 0 and int(k) - j < 3000 and (int(w[j]) & 0xffff0000) != 0xf8210000 or (int(w[j]) & 3) != 1: j -= 1
                print('%d: %x %s r%d,%d(r%d)  in function %x' % (off, a, n, x >> 21 & 31, off, x >> 16 & 31, v + 4 * j))
