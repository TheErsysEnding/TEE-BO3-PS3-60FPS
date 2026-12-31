"""arguments of the client rays in one picture: 1935a4(result, start, end, box, ?, ?, ...)"""
import sys, time, struct; sys.path.insert(0, '@BO3@/build/wf1/r2_rays'); snap = sys.argv[1]; from rig import *
m = rig(snap, 'main'); n0 = [0]
def fl(mm, a, n=3):
    try: return tuple(round(x, 3) for x in struct.unpack('>%df' % n, mm.read(a & 0xffffffff, 4 * n)))
    except Exception as e: return 'bad %x' % a
def h1932c0(mm):
    r = mm.regs.r; sp = r[1]; ig = mm.r32((sp + 116) & 0xffffffff)
    print('1932c0 res %x start %s end %s r6(ignore?) %x mask r7 %x r8 %x r9 %x r10 %x stk %x from %s' % (r[3], fl(mm, r[4]), fl(mm, r[5]), r[6], r[7], r[8], r[9], r[10], ig, mm.name(mm.regs.lr)))
    try: print('     filter', [hex(x) for x in mm.r32(ig, 6)])
    except Exception as e: print(e)
    return 'original'
def h1935a4(mm):
    r = mm.regs.r; print('1935a4 r3 %x r4 %x r5 %x r6 %x r7 %x r8 %x r9 %x r10 %x from %s' % (*[r[i] & 0xffffffff for i in range(3, 11)], mm.name(mm.regs.lr))); return 'original'
def h44(mm):
    r = mm.regs.r; print('44de0 r3 %x r4 %x r5 %x r6 %x r7 %x r8 %x r9 %x r10 %x from %s' % (*[r[i] & 0xffffffff for i in range(3, 11)], mm.name(mm.regs.lr))); return 'original'
def h17(mm):
    r = mm.regs.r; print('17ca90 r3 %x r4 %x r5 %x r6 %x r7 %x r8 %x r9 %x r10 %x start %s end %s from %s' % (*[r[i] & 0xffffffff for i in range(3, 11)], fl(mm, r[4]), fl(mm, r[5]), mm.name(mm.regs.lr))); return 'original'
m.hook(0x1932c0, py=h1932c0, args=0); m.hook(0x1935a4, py=h1935a4, args=0); m.hook(0x44de0, py=h44, args=0); m.hook(0x17ca90, py=h17, args=0)
def h191(mm):
    r = mm.regs.r; print('    191a78 entity %d frac %s' % (r[4], fl(mm, r[5] + 16, 1))); return 'original'
m.hook(0x191a78, py=h191, args=0)
r = run(m, 'main'); print(m.where(r)[:100], r.n)
m.close()
