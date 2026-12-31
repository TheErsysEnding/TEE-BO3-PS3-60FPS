import sys; sys.path.insert(0, '@BO3@/build/wf1/r2_rays'); from tpic import *
m = rig('fire', 'server'); m.option('cleanstack', 1); m.keep(); r = run(m, 'server'); a = m.read(0x100dbc00, 0x100); sp = m.r32(0x100dbc50); m.reset(); W, S, K = load_parts(m, ['fig'], regen=False); r = run(m, 'server'); b = m.read(0x100dbc00, 0x100); c = m.reset() or m.read(0x100dbc00, 0x100)
for i in range(0, 256, 16): print('%x' % (0x100dbc00 + i), a[i:i+16].hex(' ', 4), '|', b[i:i+16].hex(' ', 4), '|', c[i:i+16].hex(' ', 4), '***' if a[i:i+16] != b[i:i+16] else '')
print(m.map.__doc__)
