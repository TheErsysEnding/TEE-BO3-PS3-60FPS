"""Pixel programs of the graphics chip as text: dec(bytes) -> list of lines; fpdis.py file.bin [offset]"""
import sys, struct; sys.stdout.reconfigure(encoding='utf8', errors='replace')
OP = 'NOP MOV MUL ADD MAD DP3 DP4 DST MIN MAX SLT SGE SLE SGT SNE SEQ FRC FLR KIL PK4 UP4 DDX DDY TEX TXP TXD RCP RSQ EX2 LG2 LIT LRP STR SFL COS SIN PK2 UP2 POW PKB UPB PK16 UP16 BEM PKG UPG DP2A TXL ?30 TXB ?32 TEXBEM TXPBEM BEMLUM REFL TIMESWTEX DP2 NRM DIV DIVSQ LIF FENCT FENCB ?3f'.split()
BR = {0: 'BRK', 1: 'CAL', 2: 'IF', 3: 'LOOP', 4: 'REP', 5: 'RET'}; IN = 'WPOS COL0 COL1 FOGC TEX0 TEX1 TEX2 TEX3 TEX4 TEX5 TEX6 TEX7 TEX8 TEX9 SSA ?'.split(); X = 'xyzw'; N = [0, 0, 1, 1, 3, 1, 1, 2, 2, 2, 2, 2, 2, 2, 2, 2, 1, 1, 0, 1, 1, 1, 1, 1, 1, 3, 1, 1, 1, 1, 1, 3, 0, 0, 1, 1, 1, 1, 2, 1, 1, 1, 1, 3, 1, 1, 3, 2, 1, 2, 1, 2, 2, 2, 2, 1, 2, 1, 2, 2, 1, 0, 0, 0]
N[1] = 1; N[2] = 2; N[3] = 2; N[5] = 2; N[6] = 2
def dec(b, limit=600):
    """(lines, constants, temp registers used)"""
    O, o, regs, K = [], 0, set(), 0
    while o + 16 <= len(b) and len(O) < limit:
        w = [x >> 16 | (x & 0xffff) << 16 for x in struct.unpack_from('>4I', b, o)]; pos = o; o += 16; d, s = w[0], w[1:]; op = d >> 24 & 63; br = s[1] >> 31; c = None
        if any(v & 3 == 2 for v in s[:max(1, N[op])]) or br and any(v & 3 == 2 for v in s[:1]): c = struct.unpack_from('>4I', b, o); c = [struct.unpack('>f', struct.pack('>I', x >> 16 | (x & 0xffff) << 16))[0] for x in c]; o += 16; K += 1
        def src(k):
            v = s[k]; t = v & 3; sw = ''.join(X[v >> 9 + 2 * i & 3] for i in range(4)); sw = sw[0] if len(set(sw)) == 1 else '' if sw == 'xyzw' else sw; r = v >> 2 & 63; n = ('H%d' if v >> 8 & 1 else 'R%d') % r if t == 0 else 'f[%s]' % IN[d >> 13 & 15] if t == 1 else '{%s}' % ', '.join('%.6g' % x for x in c) if t == 2 else '?'
            if t == 0: regs.add(r >> 1 if v >> 8 & 1 else r)
            ab = v >> 29 & 1 if k == 0 else v >> 18 & 1; n = n + ('.' + sw if sw else ''); n = '|%s|' % n if ab else n; return '-' + n if v >> 17 & 1 else n
        cond = s[0] >> 18 & 7; cc = '' if cond == 7 else '(%s.%s)' % (['FL', 'LT', 'EQ', 'LE', 'GT', 'NE', 'GE', 'TR'][cond], ''.join(X[s[0] >> 21 + 2 * i & 3] for i in range(4)))
        if br: t = '%s %s  -> else %d end %d' % (BR.get(op & 7, '?%d' % op), cc, (s[1] >> 2 & 0x1fffffff) >> 2, (s[2] >> 2 & 0x7fffffff) >> 2)
        else:
            m = ''.join(X[i] for i in range(4) if d >> 9 + i & 1); half = d >> 7 & 1; r = d >> 1 & 63; nod = d >> 30 & 1; pr = ' XHB'[d >> 22 & 3].strip() if (d >> 22 & 3) else ''; sc = s[1] >> 28 & 7; t = OP[op] + ({1: '_x2', 2: '_x4', 3: '_x8', 5: '_d2', 6: '_d4', 7: '_d8'}.get(sc, '')) + ('_sat' if d >> 31 else '') + ('.' + pr if pr else '') + (' CC' if d >> 8 & 1 else '')
            dst = '-' if nod else ('H%d' if half else 'R%d') % r + ('.' + m if m != 'xyzw' else '')
            if not nod and op not in (0, 18, 61, 62): regs.add(r >> 1 if half else r)
            t += ' ' + dst + ', ' + ', '.join(src(k) for k in range(N[op])) + (' tex%d' % (d >> 17 & 15) if OP[op] in ('TEX', 'TXP', 'TXD', 'TXL', 'TXB', 'TEXBEM', 'TXPBEM') else '') + (' ' + cc if cc else '')
        O.append('%3x %s' % (pos >> 4, t))
        if d & 1: break
    return O, K, regs
if __name__ == '__main__':
    b = open(sys.argv[1], 'rb').read(); L, K, R = dec(b[int(sys.argv[2], 16) if len(sys.argv) > 2 else 0:]); print('\n'.join(L)); print(len(L), 'Befehle,', K, 'Konstanten, Register', sorted(R))
