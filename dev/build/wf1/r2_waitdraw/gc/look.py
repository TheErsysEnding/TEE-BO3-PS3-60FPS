import sys, os; ARGS = sys.argv[:]; SRC = open('@BO3@/build/wf1/r2_waitdraw/early/test.py').read(); i = SRC.index("if __name__ == '__main__' and WT:"); sys.argv = ['x']; exec(SRC[:i]); sys.argv = ARGS
C = json.load(open(D + 'gc/live.json')); part(); import partlive; partlive.O = D + 'gc/'; B, V, info = partlive.make(C); V0 = {'1': V['0']}
def spe(S):
    for a in (0x2cda720, 0x2cf32d0, 0x2cc34d8, 0x2d0b9f0): S.m.w32(a, 0x35000000)
def show(S, t):
    m = S.m; print('--', t)
    for a, n in ((0x36db6380, 0x120), (0x36d148c0, 0x40), (0x36db2e10, 0x20), (0x36db3ac0, 0x20), (0x36db3cd0, 0x20)):
        w = m.r32(a, n // 4)
        for i in range(0, n // 4, 8): print('  %x: ' % (a + 4 * i), ' '.join('%08x' % x for x in w[i:i + 8]))
def logput(S):
    """the program place of the transfer that writes 36db63e0"""
    real = S.spu; m = S.m; LOG = D + 'sim/out/spulog.bin'
    def spu(j, prog, size, a):
        if not S.name(j).startswith('fx_'): return real(j, prog, size, a)
        m.call(SPUOPT, 10, 1); m.call(SPUOPT, 1); r = real(j, prog, size, a); m.call(SPUOPT, 2); L = open(LOG, 'rb').read()
        for i in range(0, len(L), 16):
            k, sz, ea, pc = struct.unpack_from('<4I', L, i)
            if k in (0, 1, 2, 3) and ea <= 0x36db63ec < ea + sz: print('   ', S.name(j), j.nr, ('get', 'put', 'aget', 'aput')[k], '%x' % ea, sz, 'pc %x ls %x' % (pc & 0x3ffff, pc >> 18 << 4))
        return r
    S.spu = spu
for n, q in (('original', dict(B=[], V=V0, prep=logput)), ('PPE collects', dict(B=B, V=V, prep=spe))): S1, a, o1, e1 = go('fire', 0, False, 'ret', **q); show(S1, n); S1.m.close()
