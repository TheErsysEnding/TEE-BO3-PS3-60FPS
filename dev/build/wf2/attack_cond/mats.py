"""mats.py: names of the built-in materials in the table at 408 << 16 + 28672 .. 29984 (snapshot)"""
import sys; sys.path.insert(0, 'src/ppc'); import ppcrun
m = ppcrun.Machine(ppcrun.BASE, snap='@BO3@/logs/snap/r20'); b = 408 << 16
def s(p):
    if not p or not m.mapped(p, 64): return None
    t = m.read(p, 64).split(b'\0')[0]
    return t.decode() if len(t) > 2 and all(32 < c < 127 for c in t) else None
n = 0
for o in range(28640, 30020, 4):
    p = m.r32(b + o)
    if not p or not m.mapped(p, 64): continue
    t = s(m.r32(p)) 
    if t: print('%d(408) = %x %s' % (o, p, t)); n += 1
print(n); m.close()
