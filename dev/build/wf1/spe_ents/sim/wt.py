import sys, os; sys.path.insert(0, '@BO3@/build/wf1/spe_ents/sim'); from sim import *
sn, JN, img, ad = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4], 16); S = Sim(sn, order='lazy', skip=['entity_offload_spu']); m = S.m; real = S.spu; b = open(img, 'rb').read(); m.map(0x41200000, 0x100000); m.write(0x41200000, b); W_ = D + 'sim/out/watch.txt'; open(W_, 'w').close()
def spu(j, prog, size, a):
    if S.name(j) != JN: return real(j, prog, size, a)
    m.call(SPUOPT, 14, ad)
    try: real(j, 0x41200000, len(b), a)
    except Exception as e: print(str(e)[:300])
    raise SystemExit
S.spu = spu
try: S.picture()
except SystemExit: pass
S.m.close(); L = open(W_).read().split('\n'); print(len(L)); print('\n'.join(L[:12])); print('...'); print('\n'.join(L[-8:]))
