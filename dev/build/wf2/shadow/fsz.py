"""fsz.py addr ...: size of functions and the functions they call"""
import sys, bisect; sys.path.insert(0, '@BO3@/src'); A = [int(x, 16) for x in sys.argv[1:]]; sys.argv = ['x']
from elfppc import Elf
e = Elf('@BO3@/input/EBOOT.elf')
for a in A:
    i = bisect.bisect_right(e.starts, a) - 1; b = e.starts[i + 1]; C = []
    for x in range(a, b, 4):
        w = e.u(x)
        if w >> 26 == 18 and w & 3 == 1:
            d = w & 0x3fffffc; d -= (d & 0x2000000) << 1; C.append('%x' % (x + d))
    print('%x size %d calls %s' % (a, b - a, ' '.join(C[:24])))
