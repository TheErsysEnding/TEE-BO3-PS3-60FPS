"""listrec.py snap: the 48 byte records of the draw lists of every camera record (quaternion, origin, scale ...)"""
import sys; ARG = sys.argv[1:]; sys.path.insert(0, '@BO3@/build/wf2/attack_order_b'); from fig import *
for name in ARG:
    m = snap.S(name)
    for fd in (0x1997400, 0x1a8ac80):
        v = m.u(fd + 0xda2cc); L = m.u(v + 1904); print(name, 'fd %x' % fd, 'lists at %x' % L, 'eye', [round(m.f(v + 0x100 + 4 * i), 2) for i in range(3)])
        if not L: print("   +700..+7a0:", ["%x" % m.u(v + i) for i in range(0x700, 0x7a0, 4)]); continue
        for st in list(range(0, 28)):
            a = L + 48 * st; w = [m.u(a + 4 * i) for i in range(12)]; f = [round(m.f(a + 4 * i), 4) if 0x30000000 < w[i] & 0x7fffffff < 0x4c000000 or w[i] & 0x7fffffff == 0 else '%x' % w[i] for i in range(12)]
            if any(w): print('   list %2d' % st, f)
