import sys; sys.path.insert(0, '@BO3@/build/wf1/attack_r2_server/a1'); from sim import *
S = Sim('fire', T35, plugin=False); m = S.m
for a in range(0xe0ce20, 0xe0d0a0, 0x30): w = m.r32(a, 12); d = a + 0x10; print('record %x: %s   module %-24s size %x count %x' % (d, ' '.join('%08x' % x for x in w), MODS.get(w[4], '?'), w[5], w[6]))
for a in (0x1cc58b8, 0x1cc58e0, 0x1cc5908, 0x1cc5930, 0x1cc5980): print('module %x %-22s' % (a, MODS.get(a, '?')), ' '.join('%08x' % x for x in m.r32(a, 10)))
for a in (0xe13880, 0xe138b0): print('physics %x' % a, ' '.join('%08x' % x for x in m.r32(a, 8)), MODS.get(m.r32(a), '?'))
for q, n in QN.items(): print(n, '%x' % q, ' '.join('%08x' % x for x in m.r32(q, 16)))
print('workers', m.r32(0xe46700)); w = m.r32(0xded9f8)
for i in range(m.r32(0xe46700)): print(i, ' '.join('%x' % x for x in m.r32(w + 0xa0 * i, 40)))
S.m.close()
