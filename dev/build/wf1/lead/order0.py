import sys; sys.path.insert(0, '@BO3@/build/wf1/replay'); from run_sv import *
m = mainthread(ms=int(sys.argv[1]) if len(sys.argv) > 1 else 25); seen = []; quiet(m, seen); m.write(0x1238f8c, b'\0'); m.skipjobs(); m.option('mode', 1)
m.hook(0x5d7610, ret=1)
r = m.call(0x1e4de4, limit=2 * 10 ** 8, check=False); print(m.where(r)); p = m.profile()
E = sorted((q, g, k, i) for (q, g), (k, i, y) in p.edges.items() if q and m.fn(q) == 0x16dee0)
for q, g, k, i in E: print('  at %x -> %x  %d calls %d instructions' % (q, g, k, i))
for f in (0x1e478c, 0x1e3cf4, 0x16dee0, 0x96d90, 0x6753ac, 0x16b87c, 0x418dec, 0x1538a0): print(hex(f), p.fns.get(f))
g = m.r32(0xf373f4); print('cg', hex(g), [hex(m.r32(g + o)) for o in (8, 12, 16, 20, 32, 36)])
m.close()
