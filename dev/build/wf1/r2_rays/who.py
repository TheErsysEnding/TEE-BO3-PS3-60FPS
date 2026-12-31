"""who.py snap: every entity test (client: crosshair and picture, server: frame): does it meet the merge condition, which object"""
import sys, collections; sys.path.insert(0, '@BO3@/build/wf1/r2_rays'); from tpic import *
snap = A[0]
def obj(m, o):
    n = m.read(o + 154, 1)[0]; ml = m.r32(o + 8); mods = [m.r32(ml + 4 * i) for i in range(n)]; sph = pc = 0
    for i, a in enumerate(mods):
        nb = m.read(a + 188, 1)[0]; bi = m.r32(a + 88)
        if not (m.r32(o + 132) >> i & 1): sph += sum(m.rf(bi + 44 * j + 36) >= 4 for j in range(nb))
        sh = m.r32(a + 120)
        if sh and m.rf(sh + 40) > 0: pc += sum(m.read(m.r32(sh + 72) + 112 * j + 21, 1)[0] for j in range(m.read(sh + 32, 1)[0]))
    s = m.read(mods[0] and m.r32(mods[0]), 40).split(b'\0')[0].decode('latin1') if mods else ''
    return 'models %d bones %d off %x hide %s flags %x balls %d pieces %d %s' % (n, struct.unpack('>H', m.read(o + 152, 2))[0], m.r32(o + 132), 'x' if any(m.r32(o + 12, 6)) else '0', struct.unpack('>H', m.read(o + 156, 2))[0], sph, pc, s)
m = rig(snap, 'main')
def cl(mm):
    r = mm.regs.r; c = r[29]; print('client ent %d type %d +5 %d +28 %d +996 %x hitloc %d mask %x | %s' % (mm.r32(c + 592) & 0xffff, mm.read(c + 2, 1)[0], mm.read(c + 5, 1)[0], mm.read(c + 28, 1)[0], mm.r32(c + 996), r[31], mm.r32(r[28] + 52), obj(mm, r[27]))); return 'original'
def sv(mm):
    r = mm.regs.r; e = r[31]; print('server ent %d byte506 %d flags %x mask %x | %s' % (mm.r32(e), mm.read(e + 506, 1)[0], r[24], mm.r32(r[23] + 52), obj(mm, r[30]))); return 'original'
m.hook(0x191eb4, py=cl, args=0); m.hook(0x5efca4, py=sv, args=0)
go(m, 'cross'); m.close(); print('---- server'); m = rig(snap, 'server'); m.hook(0x191eb4, py=cl, args=0); m.hook(0x5efca4, py=sv, args=0); go(m, 'server'); m.close()
