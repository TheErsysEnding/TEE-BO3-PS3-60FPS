import sys; ARG = sys.argv[1:]; sys.argv = ['x']
from hudfind import *
def draws(m, start, maxd=400):
    G = {}; inl = []; C = {}; ld = 0; ptr = []; pend = 0; n = 0; out = []
    for a, me, V in walk(m, start):
        if isinstance(me, str): out.append((a, 'STOP ' + me, None, None)); break
        if me >= 0x20000: continue
        ni = me >> 16; me &= 0xffff
        for i, v in enumerate(V):
            x = me if ni else me + 4 * i
            if x == 0x1efc: ld = v * 4; continue
            if 0x1f00 <= x < 0x1f80: C[ld] = v; ld += 1; continue
            G[x] = v
            if x in (0x1814, 0x1824): pend += (v >> 24) + 1; ptr.append((x, v))
            elif x in (0x1818, 0x180c, 0x1810): inl.append((x, v))
            elif x == 0x1808:
                if v == 0: out.append((a, 'DRAW', dict(G), {'n': pend, 'inl': inl, 'C': dict(C), 'ptr': ptr}))
                pend = 0; inl = []; ptr = []
            elif x == 0x1d94: out.append((a, 'CLEAR %x' % v, dict(G), None))
            elif x == 0x110: out.append((a, 'WFI', None, None))
            elif x in (0x210,): out.append((a, 'TARGET %x' % v, None, None))
        if len(out) > maxd: break
    return out
if __name__ == '__main__':
    for sn, L0 in (('r20', [0x3000ce0c, 0x30010e0c, 0x30018e4c, 0x30020e4c, 0x30025320, 0x30030e4c, 0x3003115c, 0x30035320, 0x30038dcc, 0x300390dc, 0x30001920, 0x30003fe8, 0x30008e0c, 0x30011920, 0x30013fe8, 0x30014e0c, 0x3001ce0c, 0x30021320, 0x30029320, 0x30031410, 0x30039410, 0x3003d410, 0x3003f048]), ('fire', [0x300046f8, 0x30004828, 0x30004d68, 0x30005970, 0x300081d8, 0x3000ce8c, 0x30018e0c, 0x3001ce0c, 0x30020dbc, 0x30021410, 0x30024eac, 0x30029410, 0x30031410, 0x30039410, 0x3003d490, 0x30010e0c, 0x30014e0c, 0x3001d320, 0x30025320, 0x3002d320, 0x30035320, 0x300369b8])):
        m = S(sn)
        for s in L0:
            D = draws(m, s, 150); print(sn, '%x' % s, len([x for x in D if x[1] == 'DRAW']), 'draws, targets', [x[1][7:] for x in D if x[1][:6] == 'TARGET'][:12], 'end', '%x' % D[-1][0], D[-1][1])
