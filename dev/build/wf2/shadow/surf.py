from view import *
import sys
def f(a,n): return ' '.join('%8.8x'%x if (abs(y)<1e-6 or abs(y)>1e6) and x else '%.3f'%y for x,y in zip(struct.unpack('>%dI'%n,rd(a,4*n)),struct.unpack('>%df'%n,rd(a,4*n))))
def h(a,n): return ' '.join('%08x'%x for x in struct.unpack('>%dI'%n,rd(a,4*n)))
A=[int(x,16) for x in sys.argv[1].split(',')]; n=int(sys.argv[2],16)
for a in A:
    print('%x'%a)
    for o in range(0,n,32): print('  +%02x'%o,h(a+o,8),'|',f(a+o,8))
