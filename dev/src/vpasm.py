"""Assembler for the vertex programs of the graphics chip (counterpart of vpdis.dec): asm(text) -> 4 words
Syntax as vpdis prints it: 'MAD R3.xyz, v.pos.xyzx, c[392].w, c[392].xyzx', 'ARL A0, R0', 'MUL R1, v.wgt.x, c[A0.x+3]', two operations joined by ' ; '"""
import re, sys; sys.path.insert(0, '@BO3@/src')
from vpdis import VO, SO, IN, OUT, X, dec
class E:
    def __init__(s): s.inp = None; s.c = None; s.idx = None; s.w = [0, 0, 0, 0]
def swz(t):
    t = t or 'xyzw'; t = t * 4 if len(t) == 1 else t + t[-1] * (4 - len(t)); return sum(X.index(ch) << (14 - 2 * i) for i, ch in enumerate(t))
def src(e, t, k):
    """returns the 17 bits of operand k; notes input, constant and index register of the instruction"""
    t = t.strip(); v = 0; ab = 0
    if t[0] == '-': v |= 1 << 16; t = t[1:]
    m = re.match(r'^\|(.*?)\|(.*)$', t)
    if m: ab = 1; t = m.group(1) + m.group(2)
    m = re.match(r'^(R\d+|v\.\w+|c\[[^\]]+\])(?:\.([xyzw]+))?$', t); assert m, t; r, sw = m.groups(); v |= swz(sw)
    if r[0] == 'R': v |= 1 | int(r[1:]) << 2
    elif r[0] == 'v': n = IN.index(r[2:]); assert e.inp in (None, n), 'zwei Eingaben: ' + t; e.inp = n; v |= 2
    else:
        q = r[2:-1]; ix = None; m = re.match(r'^(A[01]\.[xyzw])\s*(?:\+\s*(\d+))?$', q) or re.match(r'^(\d+)\+(A[01]\.[xyzw])$', q)
        if m and q[0] == 'A': ix = m.group(1); n = int(m.group(2) or 0)
        elif m: ix = m.group(2); n = int(m.group(1))
        else: n = int(q)
        assert e.c in (None, (n, ix)), 'zwei Konstanten: ' + t; e.c = (n, ix); v |= 3
    e.w[0] |= ab << (21 + k); return v
def mask(t): return [c in (t or 'xyzw') for c in X]
VA = {'MOV': [0], 'ARL': [0], 'FRC': [0], 'FLR': [0], 'SSG': [0], 'ADD': [0, 2], 'MAD': [0, 1, 2], 'SFL': [], 'STR': [], 'TXL': [0]}
def asm(text, end=0):
    e = E(); S = [0x1b02] * 3; d0 = 0; vo = so = 0; dst = 31; vt = st = 63; vm = [0] * 4; sm = [0] * 4; vres = 0; used = [0] * 3; cond = 7; sel = [0, 1, 2, 3]; test = 0
    m = re.search(r'\(cond (\d)\.([xyzw]{4})\)\s*$', text)
    if m: text = text[:m.start()]; test = 1; cond = int(m.group(1)); sel = [X.index(c) for c in m.group(2)]
    for part in text.split(' ; '):
        op, rest = part.strip().split(' ', 1); sat = op.endswith('_sat'); op = op[:-4] if sat else op; P = [p.strip() for p in re.split(r',\s*(?![^\[]*\])', rest)]; D = P[0].split('/'); A = P[1:]
        if op in SO and not (op in VO and vo == 0 and op == 'MOV' and ' ; ' not in text) and not (op == 'MOV' and vo == 0):
            so = SO.index(op); assert len(A) == 1; S[2] = src(e, A[0], 2); used[2] = 1
            for d in D:
                r, _, mk = d.partition('.')
                if r[0] == 'R': st = int(r[1:]); sm = mask(mk)
                else: assert not vres; dst = OUT.index(r); sm = mask(mk)
        else:
            vo = VO.index(op); K = VA.get(op, [0, 1]); assert len(A) == len(K), part
            if sat: d0 |= 1 << 26
            for k, a in zip(K, A): S[k] = src(e, a, k); used[k] = 1
            for d in D:
                r, _, mk = d.partition('.')
                if r[0] == 'R': vt = int(r[1:]); vm = mask(mk)
                elif r[0] == 'A': vt = int(r[1:]); vm = mask(mk)
                elif r == 'CC': d0 |= 1 << 14; vm = mask(mk)
                else: dst = OUT.index(r); vres = 1; vm = mask(mk)
    ix = 0
    if e.c and e.c[1]: ix = 1; d0 |= int(e.c[1][1]) << 24 | X.index(e.c[1][3])
    d0 |= vres << 30 | vt << 15 | test << 13 | cond << 10 | sel[0] << 8 | sel[1] << 6 | sel[2] << 4 | sel[3] << 2 | e.w[0]
    d1 = so << 27 | vo << 22 | (e.c[0] if e.c else 0) << 12 | (e.inp or 0) << 8 | S[0] >> 9
    d2 = (S[0] & 0x1ff) << 23 | S[1] << 6 | S[2] >> 11
    d3 = (S[2] & 0x7ff) << 21 | sm[0] << 20 | sm[1] << 19 | sm[2] << 18 | sm[3] << 17 | vm[0] << 16 | vm[1] << 15 | vm[2] << 14 | vm[3] << 13 | st << 7 | dst << 2 | ix << 1 | end
    return d0, d1, d2, d3
if __name__ == '__main__':
    # self test: everything vpdis can read must survive text -> words -> text; words are compared too, apart from unused fields
    from vpdis import *
    m = Mem('cs2'); n = bad = eq = 0; seen = set()
    for step in (8, 9, 12, 14, 15, 16, 17, 18, 31, 36):
        for p in programs(m, step):
            if isinstance(p[0], str): continue
            for w in p:
                if w in seen: continue
                seen.add(w); t, en = dec(w)
                if 'BR' in t or 'CAL' in t: continue
                n += 1
                try: q = asm(t, en); t2 = dec(q)[0]
                except Exception as x: print('FEHLER', t, x); bad += 1; continue
                if t2 != t: print('ANDERS', t, '|', t2); bad += 1
                elif q == w: eq += 1
                elif len(seen) % 40 == 0: print('Felder', t, ['%08x' % x for x in w], ['%08x' % x for x in q])
    print(n, 'Befehle,', eq, 'Wort fuer Wort gleich,', bad, 'falsch')
