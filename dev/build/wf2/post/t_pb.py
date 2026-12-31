"""test of pb.S in the interpreter: stamps get into the command buffer, programs are exchanged and put back"""
import sys, struct; sys.path[:0] = ['@BO3@/src/ppc', '@BO3@/build/wf2/post', '@BO3@/src']; sys.argv = ['x']
import ppcrun, pbsets, importlib.util
sp = importlib.util.spec_from_file_location('pb', '@BO3@/build/wf2/post/pb.py'); pb = importlib.util.module_from_spec(sp); sp.loader.exec_module(pb)
V = pb.make(['all1', 'regs']); o, y = pb.blocks(V, 7744); m = ppcrun.Machine(ppcrun.BASE, snap='@BO3@/logs/snap/r20c')
m.map(0xc31c0000, 0x40000); [m.write(a, d) for a, d in V[0][1] if a >= 0xc0000000]; m.write(pb.AT, o); m.hook(0x3db9a8, ret=0)
d = m.r32(0xa79bd4); c = m.r32(d + 160); p0, end = m.r32(c + 8), m.r32(c + 4); print('context %x %x write %x end %x' % (d, c, p0, end)); m.w32(c + 4, p0 + 0x1000); m.keep()
r = m.call(y['pb_e0'] + 8 * 12); p1 = m.r32(c + 8); print(r, 'written', p1 - p0, 'bytes', ['%08x' % x for x in m.r32(p0, (p1 - p0) // 4)], 'abi', r.abi); assert p1 - p0 == 16
assert m.r32(p0, 4) == (0x41800, 0x01000000 | (7744 + 24) << 4, 0x41800, 0x01000000 | (7744 + 25) << 4); m.reset()
for i in list(range(len(V))) + [3, 0]:
    r = m.call(y['pb_set'], i); assert r.stop == 'ret' and not r.abi, r
    want = dict(V[0][1]); [want.__setitem__(a, b + want[a][len(b):]) for a, b in V[i][1]]
    for a, b in want.items(): assert m.read(a, len(b)) == b, (i, hex(a))
print(len(V), 'variants set and put back,', r.n, 'instructions'); m.close()
