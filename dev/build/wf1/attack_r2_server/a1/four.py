"""what stands at the four words that depend on the cut, and which instruction of which program writes them"""
import sys, collections; sys.path.insert(0, '@BO3@/build/wf1/attack_r2_server/a1'); from sim import *
sn = 'fire'; S = Sim(sn, T35, order='lazy', skip=['entity_offload_spu']); m = S.m
FS = m.r32(0x16f961c); A = m.r32(FS + 0x9c8); print('system %x ring %x tables' % (FS, A), ' '.join('%x:%x' % (o, m.r32(FS + o)) for o in range(0x8e0, 0xa20, 4)))
for a in range(0x36db6380, 0x36db6500, 0x20): print('%x (ring + %x)  %s' % (a, a - A, ' '.join('%08x' % x for x in m.r32(a, 8))))
real = S.spu; C = collections.Counter(); K = 'get put aget aput start'.split()
def spu(j, prog, size, a):
    n = S.name(j)
    if n != 'fx_update_portalled': return real(j, prog, size, a)
    m.call(SPUOPT, 1); r = real(j, prog, size, a); m.call(SPUOPT, 2); L = open(D + 'out/spulog.bin', 'rb').read()
    for i in range(0, len(L), 16):
        k, sz, ea, pc = struct.unpack_from('<4I', L, i)
        if K[k] in ('aget', 'aput') or 0x36db6380 <= ea < 0x36db6500: C[K[k], '%x' % pc, '%x' % (ea & ~127), 'ring+%x' % ((ea & ~127) - A) if 0 <= ea - A < 0x1000 else '']+= 1
    return r
S.spu = spu
def end(m): raise SystemExit
m.hook(0x41e8e0, py=end)
try: S.clock(); S.m.call(0x1e4de4, check=False)
except SystemExit: pass
for a in range(0x36db6380, 0x36db6500, 0x20): print('after %x (ring + %x)  %s' % (a, a - A, ' '.join('%08x' % x for x in m.r32(a, 8))))
D2 = collections.Counter()
for (k, pc, ea, z), v in C.items():
    if z: D2[k, pc, z] += v
    else: D2[k, pc, 'elsewhere ' + ('stack/ls' if int(ea, 16) < 0x10000 else ea[:5] + '...')] += v
for k, v in sorted(D2.items(), key=lambda q: -q[1])[:60]: print('%6d' % v, *k)
S.m.close()
