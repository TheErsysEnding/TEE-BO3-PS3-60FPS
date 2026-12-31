import sys; sys.path.insert(0, '@BO3@/build/wf1/r2_waitdraw/sim'); sys.argv = ['x']
from sim import *
for e in ('zm_t36s', 'zm_talls'):
    p = '@BO3@/build/patch/%s.elf' % e
    print(e, [(hex(v), hex(len(b)), hex(ms)) for v, (b, ms) in segm(p).items()])
    S = Sim('r20c', p, skip=[]); print(['%x' % S.m.r32(a) for a in (0x2cda720, 0x2cf32d0, 0x2cc34d8, 0x2d0b9f0, 0x2ca0000, 0x28ee30, 0x281e08, 0xe0ce94, 0x43ea24)]); S.m.close()
j = json.load(open('@BO3@/build/patch/zm_talls.parts.json')); print(str(j['config'])[:1500]); print(str(j['direct'])[:600])
