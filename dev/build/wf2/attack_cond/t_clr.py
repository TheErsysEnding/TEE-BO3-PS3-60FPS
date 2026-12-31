"""t_clr.py: the scene clear with bits f3 (game) and 3 (part C) in the interpreter: which commands differ and what the program remembers about the chip afterwards"""
import dis, inspect                                            # first: another folder in the path has a dis.py of its own
import sys, struct; sys.path[:0] = ['@BO3@/src/ppc', '@BO3@/build/wf2/post']; sys.argv = ['x']
from t_d import *
def cmds(b):
    w = struct.unpack('>%dI' % (len(b) // 4), b); i = 0; L = []
    while i < len(w):
        k = w[i] >> 18 & 2047; me = w[i] & 0xffff
        if w[i]: L += [(me + (0 if w[i] >> 30 & 1 else 4 * j), v) for j, v in enumerate(w[i + 1:i + 1 + k])]
        i += 1 + k
    return L
for sn in ('r20', 'fire'):
    m, c = machine(sn); ST = 0x195ae70; print(sn, 'words before: wanted %x %x, in the chip %x %x' % tuple(m.r32(ST + 1144, 4)))
    for w0 in (None, 0x00008800, 0x18128911):
        O = {}
        for bits in (0xf3, 3):
            m.reset()
            if w0 is not None: m.w32(ST + 1144, w0); m.w32(ST + 1152, w0)
            else: m.w32(ST + 1144, *K0) if 'K0' in globals() else None
            m.write(0x2c9e0a0, bytes(16)); p0 = m.r32(c + 8); r = m.call(0x427994, ST, bits, 0x2c9e0a0, 0, 0, 0, 0, f=(0.0,)) if True else None; assert r.stop == 'ret', r.msg; p1 = m.r32(c + 8); O[bits] = cmds(m.read(p0, p1 - p0)); print('   state word %s bits %02x:' % ('as recorded' if w0 is None else '%08x' % w0, bits), ' '.join('%x=%x' % q for q in O[bits]), '| words behind: %x %x %x %x' % tuple(m.r32(ST + 1144, 4)), '| other memory', [('%x' % a, o.hex()[:16], n.hex()[:16]) for a, o, n in m.changed() if not (p0 <= a < p1) and not ST + 1144 <= a < ST + 1160][:6])
    m.close()
