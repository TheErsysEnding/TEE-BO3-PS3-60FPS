"""masks.py: contents of the collision pieces of all kinds of zombies and what the masks of the rays leave of them"""
import sys, collections; sys.path.insert(0, '@BO3@/build/wf1/r2_rays'); from tpic import *
M = {'melee': 0x280a893, 'look': 0x2280e803, 'client shot': 0x280e813, 'cross': 0x280b001, 'x': 0x2806831}
for snap in ('fire', 'r20c'):
    m = rig(snap, 'server'); C = collections.defaultdict(set)
    for i in range(2084):
        o = 0x22ce060 + 160 * i; b = m.read(o, 160); ml, sk = struct.unpack_from('>I', b, 8)[0], struct.unpack_from('>I', b, 44)[0]; n = b[154]
        if not n or n > 6 or ml < 0x10000 or not sk: continue
        al = 0; cs = []
        try: mods = m.r32(ml, n) if n > 1 else (m.r32(ml),); nm = m.read(m.r32(mods[0]), 48).split(b'\0')[0].decode('latin1'); [m.r32(a + 120) for a in mods]
        except Exception: continue
        for a in mods:
            sh = m.r32(a + 120)
            if sh and m.rf(sh + 40) > 0:
                pc = m.r32(a + 80); k = sum(m.read(m.r32(sh + 72) + 112 * j + 21, 1)[0] for j in range(m.read(sh + 32, 1)[0]))
                for j in range(k): c = m.r32(pc + 36 * j + 28); al |= c; cs.append(c)
        if cs: C[tuple(sorted(set(cs)))].add(nm)
    for c, s in sorted(C.items(), key=lambda x: -len(x[1])): print(snap, ['%x' % x for x in c], {k: ['%x' % (x & v) for x in c] for k, v in M.items()}, len(s), sorted(s)[:3])
    m.close()
