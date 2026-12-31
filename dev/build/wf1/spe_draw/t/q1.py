import sys; sys.path.insert(0, '@BO3@/build/wf1/spe_draw/sim'); from draw import *
S = Sim('fire', T35, order='lazy', skip=['entity_offload_spu']); m = S.m; r = S.picture(); Q = 0x1c24e80
def dump(t):
    print(t)
    for st in range(30):
        w = m.r32(Q + st * 0x880, 32)
        if any(w): print(st, ' '.join('%x' % v for v in w))
dump('before'); before = [m.read(Q + st * 0x880, 0x880) for st in range(30)]
rest(S); dump('after')
for st in range(30):
    b = m.read(Q + st * 0x880, 0x880)
    if b != before[st]:
        for i in range(0, 0x800, 16):
            if b[128 + i:144 + i] != before[st][128 + i:144 + i]: print(st, i // 16, b[128 + i:144 + i].hex())
print(' '.join('%x' % v for v in m.r32(0x1c24e28, 24)))
