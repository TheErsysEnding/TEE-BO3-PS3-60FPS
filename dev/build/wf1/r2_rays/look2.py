import sys; sys.path.insert(0, '@BO3@/build/wf1/r2_rays'); from tpic import *; from cap import at
m = rig('fire', 'main'); fl = lambda a, n=3: [round(x, 2) for x in m.rf(a & 0xffffffff, n)]
cg = m.r32(0xf373fc); print('client objects %x' % cg)
for n in (11, 12, 47, 48): o = cg + 1592 * n; print(n, 'type', m.read(o + 2, 1)[0], 'box', fl(o + 64, 6), 'origin?', fl(o + 52), 'num', m.r32(o + 592))
base, sz = m.r32(0x249d3d0), m.r32(0x249d3d4); print('server entities %x size %d' % (base, sz))
for n in (0, 11, 12): e = base + sz * n; print(n, m.r32(e), 'rec', fl(0x24933d0 + 32 * n, 8)); print('   ', {k: fl(e + k) for k in range(0, 500, 4) if all(100 < abs(x) < 20000 for x in m.rf(e + k, 2)) })
R = at(m, 'main', 0x1932c0, 1); r = R.r; print('1932c0', ['%x' % (r[i] & 0xffffffff) for i in range(3, 11)], 'stack', ['%x' % x for x in m.r32((r[1] + 112) & 0xffffffff, 4)], 'from', m.name(m.lr0), fl(r[4]), fl(r[5])); m.close()
m = rig('fire', 'server'); R = at(m, 'server', 0x5f0c58, 1); r = R.r; print('5f0c58', ['%x' % (r[i] & 0xffffffff) for i in range(3, 11)], 'stack', ['%x' % x for x in m.r32((r[1] + 112) & 0xffffffff, 4)], 'from', m.name(m.lr0), fl(r[4]), fl(r[5])); m.close()
