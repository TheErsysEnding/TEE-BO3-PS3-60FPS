import sys; sys.path.insert(0, '@BO3@/build/wf1/replay'); from run_sv import *
m = mainthread()
for n, a in (('nuge_physics?', 0xE13880), ('nuge_collision?', 0xE138B0), ('HUD', 0xDFEF80)):
    w = m.r32(a, 12); print(n, hex(a), [hex(x) for x in w])
    for x in w[:1]:
        if 0x10000 < x < 0x3000000: print('   ', [hex(y) for y in m.r32(x, 8)])
Q = [0xe467d0, 0xe46850, 0xe46810, 0xe46750, 0xe46790, 0xe46890]
print({hex(q): [hex(x) for x in m.r32(q, 4)] for q in Q})
print('count of jobs max', hex(m.r32(0x254a0)), hex(m.r32(0x254a4)))
m.close()
