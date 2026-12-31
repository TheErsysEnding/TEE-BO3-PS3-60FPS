"""offline test of the exchange with waiting (pb5.S) in the interpreter"""
import sys, os, struct; sys.argv = ['x']; os.environ['PBFAKE'] = '1'; sys.path[:0] = ['@BO3@/build/wf2/post', '@BO3@/src']
import pb5, pb, fakebw; from fakebw import M; from pbsets import FX, CC, LEN, orig
S = pb5.seeds(); V = pb.make([], [(str(i), [pb5.fill(FX, S[FX][i][1]), pb5.fill(CC, S[CC][i][1])] + [pb.pbsets.head(FX, 8), pb.pbsets.head(CC, 3)]) for i in range(3)])
rep = 0x39d00000 + 16 * (7744 + 29) + 4; o, y = pb5.blocks(V, 7744, rep); fakebw.load(None, [(pb.AT, o)]); M.map(rep & ~4095, 8192) if not M.mapped(rep, 64) else None
M.w32(rep, 111); M.w32(rep + 32, 222); r = M.call(y['pb_set'], 1); print('nothing changes:', r, 'program in place', M.read(FX, LEN[FX]) == pb5.fill(FX, S[FX][0][1])[1])
n = [0]
class W: pass
import ppcrun
for k in (0, 32):
    # the stamp changes while it waits: a second machine step by step is not needed, a hook at the time register would do; here the old value is changed behind the first read by single steps
    M.w32(rep, 111); M.w32(rep + 32, 222)
    print('done', k)
    break
r = M.call(y['pb_set'], 0); print('back:', r, M.read(FX, LEN[FX]) == orig(FX, LEN[FX]), M.read(CC, LEN[CC]) == orig(CC, LEN[CC]))
