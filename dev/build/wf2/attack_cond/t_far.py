"""t_far.py: far.S in the interpreter: 3c81a0 (triangle on the far plane) with and without the part: chip state at its draw, the next draw behind it, all memory"""
import dis, inspect                                            # first: another folder in the path has a dis.py of its own
import sys, struct, json; sys.path[:0] = ['@BO3@/src/ppc', '@BO3@/build/wf2/post']; ARG = sys.argv[1:]; sys.argv = ['x']
from t_d import *; from t_d2 import flat
AF, CW = 0xd3a200, 0x2c9eae0; ST = 0x195ae70; MAT = 0x1980000 + 28852
FAR = ppcrun.ppc([H + 'far.S'], AF, defs=('CWORK=%#x' % CW,), syms={'a425580': 0x425580}, out='attack_cond_far')
PL = ((0x3cec20, 0x388000f3, 'c_mask'), (0x3db884, 0x60000000, 'c_paint'))
def pfar(m, on, sw=0, flag=0):
    m.write(AF, FAR[0]); m.w32(CW, sw, flag)
    for a, o, n in PL: m.w32(a, 0x48000001 | (FAR[1][n] - a) & 0x3fffffc if on else o)
RG = (0x324, 0x310, 0x314, 0x318, 0x320, 0x304, 0xa6c, 0xa70, 0xa74, 0x183c, 0x328, 0x1830, 0x60)
if __name__ == '__main__':
    print(len(FAR[0]), {k: hex(v) for k, v in FAR[1].items()})
    for sn in ('r20', 'fire'):
        m, c = machine(sn); print(sn, ['%x %08x' % (a, m.r32(a)) for a, _, _ in PL], 'material %x' % m.r32(MAT)); S = {}
        for name, on, sw, flag in (('game', 0, 0, 0), ('part, not cleared', 1, 0, 1), ('part, cleared', 1, 0, 0)):
            m.reset(); pfar(m, on, sw, flag); G = {}; S[name] = []
            for k in range(2):
                m.w32(CW + 4, flag); b, r, p0 = go(m, c, 0x3c81a0); R, G, C = drawcmp.draws(m, flat(m, b), G); S[name].append((b, R)); D = [d for d in R if d[0] == 'DRAW']
                print('  %-18s %d %d words, draws %d, %s, corners %s' % (name, k + 1, len(b) // 4, len(D), ' '.join('%x=%s' % (q, '%x' % (D[0][2].get(q, D[0][5].get(q)) or 0)) for q in RG if q in D[0][2] or q in D[0][5]), [struct.unpack('>f', struct.pack('>I', x[1]))[0] for x in D[0][7] if x[0] == 0x1818]), 'flag', m.r32(CW + 4), 'words 1144.. %x %x %x %x' % tuple(m.r32(ST + 1144, 4)))
            # another draw behind it: the same function again as the game has it = a material with its own state
            m.w32(CW + 4, 0); b, r, p0 = go(m, c, 0x3c81a0); R, G, C = drawcmp.draws(m, flat(m, b), G); D = [d for d in R if d[0] == 'DRAW']; print('     next draw: 324=%x 310=%x' % (D[0][2].get(0x324, 99), D[0][2].get(0x310, 99)), 'words 1144.. %x %x %x %x' % tuple(m.r32(ST + 1144, 4)))
        print('  cleared = byte-identical to the game:', [x[0] == y[0] for x, y in zip(S['game'], S['part, cleared'])])
        m.close()
