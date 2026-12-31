from pool2 import *
v = u(0x305a24d8, 44); print(' '.join('%08x' % x for x in v)); print(['%x' % x for x in u(0x305a1e54, 14)])
t = 0x305a1e54; print(rd(t + 8, 40).hex(' ', 4))
