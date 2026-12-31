"""vpos.py rec address(hex) [all]: the instructions of a vertex program that lead to the position (same decoding as check() in filt.c), with random numbers"""
import sys; from lib import *
OPV = 'NOP MOV MUL ADD MAD DP3 DPH DP4 DST MIN MAX SLT SGE ARL FRC FLR SEQ SFL SGT SLE SNE STR SSG'.split(); OPS = 'NOP MOV RCP RCC RSQ EXP LOG LIT BRA BRI CAL CLI RET LG2 EX2 SIN COS BRB CLB PSH POP'.split()
def prog(m, a):
    I = []; 
    while 1:
        w = int(m.arr(a, 1, '>u4')[0]); a += 4
        if w == 0x20000: return I
        if not w: continue
        n = w >> 18 & 0x7ff; V = m.arr(a, n, '>u4'); a += 4 * n
        if w & 0x1ffc == 0xb80: I += [tuple(int(x) for x in V[k:k + 4]) for k in range(0, n, 4)]
def show(I):
    for i, (d0, d1, d2, d3) in enumerate(I):
        vop, sop = d1 >> 22 & 31, d1 >> 27; q = [(d1 & 255) << 9 | d2 >> 23, d2 >> 6 & 0x1ffff, (d2 & 63) << 11 | d3 >> 21]; dst = d3 >> 2 & 31; vm = d3 >> 13 & 15; sm_ = d3 >> 17 & 15; c = d1 >> 12 & 1023; ip = d1 >> 8 & 15
        def src(k):
            y = q[k]; t = y & 3; n = {1: 'R%d' % (y >> 2 & 63), 2: 'v%d%s' % (ip, '[A]' if d0 >> 27 & 1 else ''), 3: 'c%d%s' % (c, '[A]' if d3 >> 1 & 1 else ''), 0: '?'}[t]; sw = ''.join('xyzw'[y >> (14 - 2 * j) & 3] for j in range(4)); return ('-' if y >> 16 & 1 else '') + ('|' if d0 >> (21 + k) & 1 else '') + n + '.' + sw
        ms = lambda x: ''.join(c_ for c_, b in zip('xyzw', (8, 4, 2, 1)) if x & b)
        s = '%3d ' % i
        if vop: s += '%-4s R%d%s.%s  %s %s %s ' % (OPV[vop] if vop < len(OPV) else vop, d0 >> 15 & 63, (' o%d' % dst if d0 >> 30 & 1 else ''), ms(vm), src(0), src(1), src(2))
        if sop: s += '| %-4s R%d%s.%s %s ' % (OPS[sop] if sop < len(OPS) else sop, d3 >> 7 & 63, (' o%d' % dst if not d0 >> 30 & 1 else ''), ms(sm_), src(2))
        s += ' cond %d test %d sat %d%s' % (d0 >> 10 & 7, d0 >> 13 & 1, d0 >> 26 & 1, ' END' if d3 & 1 else ''); print(s)
if __name__ == '__main__': m = sm.M(sys.argv[1]); show(prog(m, int(sys.argv[2], 16)))
