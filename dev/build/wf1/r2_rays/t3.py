"""server frame: rays (5f0c58) with their entity tests, pose calculations"""
import sys, time, struct, collections; sys.path.insert(0, '@BO3@/build/wf1/r2_rays'); snap = sys.argv[1]; from rig import *
from cap import own
m = rig(snap, 'server'); own(m); C = collections.Counter()
def fl(mm, a, n=3):
    try: return tuple(round(x, 2) for x in struct.unpack('>%df' % n, mm.read(a & 0xffffffff, 4 * n)))
    except Exception as e: return 'bad %x' % a
def chain(mm, n=6): return ' < '.join(mm.name(x) for x in mm.chain(mm.regs)[1:n + 1])
def ray(mm):
    r = mm.regs.r; q = mm.r32(r[6] & 0xffffffff, 9); print('5f0c58 res %x start %s end %s q %s from %s' % (r[3], fl(mm, r[4]), fl(mm, r[5]), ['%x' % x for x in q], chain(mm))); C['ray'] += 1; return 'original'
def ent(mm):
    r = mm.regs.r; n = (r[4] - 0x24933c0) // 32 if False else r[4]; C['ent'] += 1; print('    5ef8c0 sv %x frac %s' % (r[4], fl(mm, r[5] + 16, 1))); return 'original'
def pose(mm): C['38bec4'] += 1; print('        38bec4 ent %d bits %s from %s' % (mm.r32(mm.regs.r[3]), ['%08x' % x for x in mm.r32(mm.regs.r[4], 6)], chain(mm, 2))); return 'original'
def calc(mm): C['631bbc'] += 1; print('          631bbc bits %s from %s' % (['%08x' % x for x in mm.r32(mm.regs.r[4], 6)], chain(mm, 3))); return 'original'
def shot(mm): print('SHOT 2a54b0'); return 'original'
m.hook(0x5f0c58, py=ray, args=0); m.hook(0x5ef8c0, py=ent, args=0); m.hook(0x38bec4, py=pose, args=0); m.hook(0x631bbc, py=calc, args=0); m.hook(0x2a54b0, py=shot, args=0)
r = run(m, 'server'); print(m.where(r)[:100], r.n, C); m.close()
