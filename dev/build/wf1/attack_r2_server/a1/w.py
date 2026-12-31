import sys; sys.path.insert(0, '@BO3@/build/wf1/attack_r2_server/a1'); from sim import *
S = Sim('fire', '@BO3@/build/patch/zm_t36s.elf'); m = S.m
print({'%x' % a: '%08x' % m.r32(a) for a in (0x2cc34d8, 0x2cf32d0, 0x2cda720, 0x2d0b9f0, 0x43ea24, 0x43ea28, 0xe0ce94, 0x1cc598c, 0x1cc59b4, 0x1cc5964, 0x1cc58c4, 0x28ee30, 0x281e08)}); S.m.close()
