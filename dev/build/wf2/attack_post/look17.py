"""what is constant 17 when the edge smoothing is drawn, who writes it, which bytes of the head does the game read"""
import sys, struct; sys.argv = ['x']; sys.path[:0] = ['@BO3@/build/wf2/attack_post', '@BO3@/src/ppc']
import t_cube as T
m = T.machine(); m.option('tb', T.TB); C17 = 0x195b7f0 + 2048 + 16 * 17; seen = []
def at(name):
    def f(mm): seen.append((name, struct.unpack('>4f', mm.read(C17, 16)))); return 'original'
    return f
for a in (0x3cdcf4, 0x3d5904, 0x3d5a50, 0x3d5ccc, 0x3d5d70, 0x3d488c): pass
m.hook(0x3db9a8, py=lambda mm: (seen.append(('draw called from %x' % (mm.regs.lr - 4), struct.unpack('>4f', mm.read(C17, 16)), mm.r32(C17 - 2320 - 2048 + 0, 1))), 'original')[1])
T.picture(m); T.run(m)
for s in seen: print(s)
m.close()
