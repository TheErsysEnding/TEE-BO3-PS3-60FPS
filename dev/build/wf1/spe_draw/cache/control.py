"""control.py: does the check see an old value?  While the drawing jobs run in slices, words that are read through the lines are changed in main memory again and again: DIFFERENT must become greater than 0"""
import sys; sys.path[:0] = ['@BO3@/build/wf1/spe_draw/cache']; from inter import *
sym = json.load(open(H + 'sym.json'))
class Bad(ISim):
    n = 0
    def step(s):
        s.n += 1
        if s.n % 3 == 0:                                       # unused bytes of read material lines: only the check may notice it, the programs go on as before
            for a in BADW[:40]: s.m.w32(a, (s.m.r32(a) ^ 1) & 0xffffffff)
        return super().step()
import inter, pickle
R = collections.Counter(); K = {p: {int(x, 16) for x in v} for p, v in json.load(open(D + 't/pick.json')).items()}
for n, nr, rec, x in pickle.load(open(D + 'sim/out/dl_fire.pkl', 'rb')):
    if n == 'r_draw_lit_bsp':
        for k, sz, ea, pc, lr in rec:
            if k == 0 and (lr & 0xffffff) - 4 == 0x9578: R[(ea + sz - 1) & ~3] += 1
BADW = [a for a, c in R.most_common(200)]
inter.ISim = Bad; S, c = inter.go('fire', 3, 4000, False, words(False), sym); print('control: the check', 'WORKS' if c[2] else 'DOES NOT WORK', c[2], 'different units seen')
