"""Vertex programs of the graphics chip in readable form: vpdis.py name step [k]  (list of the programs a step uses; k = print program k)"""
import sys, collections; sys.path.insert(0, '@BO3@/src'); sys.stdout.reconfigure(encoding='utf8', errors='replace')
from cmdscan import *
VO = 'NOP MOV MUL ADD MAD DP3 DPH DP4 DST MIN MAX SLT SGE ARL FRC FLR SEQ SFL SGT SLE SNE STR SSG ? ? TXL'.split(); SO = 'NOP MOV RCP RCC RSQ EXP LOG LIT BRA BRI CAL CLI RET LG2 EX2 SIN COS BRB CLB PSH POP'.split()
IN = 'pos wgt nrm col0 col1 fog psz bidx t0 t1 t2 t3 t4 t5 t6 t7'.split(); OUT = 'HPOS COL0 COL1 BFC0 BFC1 FOGC PSZ TEX0 TEX1 TEX2 TEX3 TEX4 TEX5 TEX6 TEX7 TEX8 TEX9'.split(); X = 'xyzw'
def dec(w):
    d0, d1, d2, d3 = w; b = lambda v, s, n: v >> s & (1 << n) - 1
    s = [b(d1, 0, 8) << 9 | b(d2, 23, 9), b(d2, 6, 17), b(d2, 0, 6) << 11 | b(d3, 21, 11)]; ab = [b(d0, 21, 1), b(d0, 22, 1), b(d0, 23, 1)]
    ci, inp = b(d1, 12, 10), b(d1, 8, 4); ix = b(d3, 1, 1); ar = 'A%d.%s' % (b(d0, 24, 1), X[b(d0, 0, 2)])
    def src(k):
        v = s[k]; t = v & 3; r = v >> 2 & 63; z = [v >> 14 & 3, v >> 12 & 3, v >> 10 & 3, v >> 8 & 3]; sw = ''.join(X[q] for q in z); sw = '' if sw == 'xyzw' else '.' + (sw[0] if len(set(sw)) == 1 else sw)
        n = {1: 'R%d' % r, 2: 'v.' + IN[inp], 3: 'c[%d%s]' % (ci, '+' + ar if ix else '')}.get(t, '?'); n = '|%s|' % n if ab[k] else n; return ('-' if v >> 16 & 1 else '') + n + sw
    vo, so = b(d1, 22, 5), b(d1, 27, 5); dst = b(d3, 2, 5); vm = [b(d3, 16, 1), b(d3, 15, 1), b(d3, 14, 1), b(d3, 13, 1)]; sm = [b(d3, 20, 1), b(d3, 19, 1), b(d3, 18, 1), b(d3, 17, 1)]
    m = lambda q: '' if all(q) else '.' + ''.join(c for c, y in zip(X, q) if y); vres = b(d0, 30, 1); vt = b(d0, 15, 6); st = b(d3, 7, 6); O = []; sat = '_sat' if b(d0, 26, 1) else ''
    cc = '' if not b(d0, 13, 1) else ' (cond %d.%s)' % (b(d0, 10, 3), ''.join(X[b(d0, q, 2)] for q in (8, 6, 4, 2)))
    if vo:
        n = {'MOV': [0], 'ARL': [0], 'FRC': [0], 'FLR': [0], 'SSG': [0], 'ADD': [0, 2], 'MAD': [0, 1, 2], 'SFL': [], 'STR': [], 'TXL': [0]}.get(VO[vo], [0, 1])
        D = []
        if vres and dst < 31: D.append((OUT[dst] if dst < len(OUT) else 'o%d' % dst) + m(vm))
        if vt != 63: D.append(('A%d' % (vt & 1) if VO[vo] == 'ARL' else 'R%d' % vt) + m(vm))
        if b(d0, 14, 1) or b(d0, 29, 1): D.append('CC' + m(vm))
        O.append('%s%s %s, %s' % (VO[vo], sat, '/'.join(D), ', '.join(src(k) for k in n)))
    if so:
        D = []
        if not vres and dst < 31: D.append((OUT[dst] if dst < len(OUT) else 'o%d' % dst) + m(sm))
        if st != 63: D.append('R%d' % st + m(sm))
        O.append('%s %s, %s' % (SO[so] if so < len(SO) else '?', '/'.join(D), src(2) if so not in (8, 9, 10, 11, 17, 18) else '-> %d' % (b(d2, 0, 6) << 3 | b(d3, 29, 3))))
    return ' ; '.join(O) + cc, d3 & 1
def programs(m, step):
    """vertex programs loaded in a step: start slot, words; each with the number of indices drawn with it"""
    H = frame_start(m); start = max(H, key=lambda s: sum(c['words'] for c in scan(m, s)[0].values())); base, slot, ng = m.h[14], m.h[15], len(NAMES); st = []; SL = {}; ld = 0; buf = []; P = collections.OrderedDict(); src = 0; prog = ()
    for a, me, V in walk(m, start):
        if isinstance(me, str): break
        if me == 0x20000: prog = ('fremd %x' % V[0],); continue
        if me == 0x20001: src = V[0]; continue
        non = me >> 16; me &= 0xffff
        if me == 0x1800:
            k = (V[0] >> 4 & 0xfffff) - base - slot * 2 * ng
            if 0 <= k < 2 * ng:
                if k & 1:
                    if st and st[-1] == k >> 1: st.pop()
                    if k == 3: break
                else: st.append(k >> 1)
            continue
        for i, v in enumerate(V):
            x = me if non else me + 4 * i
            if x == 0x1e9c: ld = v; buf = []; new = []; prog = None
            elif 0xb80 <= x < 0xc00:
                buf.append(v)
                if len(buf) == 4: new.append(tuple(buf)); buf = []
            elif x in (0x1824, 0x1814) and st and st[-1] == step:
                if prog is None: prog = tuple(new)
                P[prog] = P.get(prog, 0) + (v >> 24) + 1
    return P
if __name__ == '__main__':
    m = Mem(sys.argv[1]); P = programs(m, int(sys.argv[2])); L = sorted(P.items(), key=lambda t: -t[1])
    if len(sys.argv) < 4:
        for k, (p, n) in enumerate(L): print('%2d: %7d Indizes, %s' % (k, n, p[0] if isinstance(p[0], str) else '%d Befehle, %d mit Matrix-Zeiger' % (len(p), sum(w[3] >> 1 & 1 for w in p))))
    else:
        for i, w in enumerate(L[int(sys.argv[3])][0]): t, en = dec(w); print('%3d %s%s' % (i, t, '   ENDE' if en else ''))
