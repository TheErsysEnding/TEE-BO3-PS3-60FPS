"""chk.py: is a new form of one of the four full-screen pixel programs the same as the game's program for ALL inputs?
    python chk.py fz|cc|cn|fx FORM [-w 960 -h 720] [-sim] [-quick]
FORM = a file with the program as text (form of post/fx.py) or as bytes (.fp/.bin), "module:NAME" / "module:TABLE:start of the key" for a text in a python file of build/wf2/post (example forms13:FX), or - (text from the standard input)
    python chk.py part FILE.json|fixp.S        takes all programs out of a finished part (the .long lines) and checks each of them
Result: line "RESULT <name>: EQUAL ..." (exit code 0) or "RESULT <name>: NOT EQUAL ..." (exit code 1) with the largest difference; first what is wrong with the form (length, registers, inputs).
Way: both programs are translated to C (own decoder, does not use post/ir.py) and calculated for all values that the inputs can have (or, where that is too many, all values that matter + many random ones),
in several models of the arithmetic (cut off / rounded, product rounded or not, NaN rules), because the chip's own rounding is not known to the last bit. Texture reads: the game's program asks first and gets free numbers,
the new one gets the same numbers only for the same coordinates; the largest difference of the coordinates is told.  -sim: also both recorded pictures frame2 and frame3 in the simulator (build/wf2/sim; its result is only told, the exit code comes from the calculation).
The largest difference is the one for free colours in the textures (a wrong decision of the edge smoothing gives up to 254 of 255 there); what it means in a real picture is told by -sim.
Not known: the chip's own rounding to the last bit (four models are calculated), the filter of the texture unit (coordinates may differ by 2e-6 = 1/500 of a pixel, told as 'coordinates').
t_chk.py puts single mistakes into the programs and shows which ones are not found (only those that change nothing)."""
import sys, struct, os, re, subprocess, json
HERE = '@BO3@/build/wf2/attack_post/fp/'; sys.path[:0] = [HERE, '@BO3@/build/wf2/post', '@BO3@/src']
sys.stdout.reconfigure(encoding='utf8', errors='replace', line_buffering=True)
SW = lambda x: x >> 16 | (x & 0xffff) << 16
OPN = {0: ('NOP', 0), 1: ('MOV', 1), 2: ('MUL', 2), 3: ('ADD', 2), 4: ('MAD', 3), 5: ('DP3', 2), 6: ('DP4', 2), 8: ('MIN', 2), 9: ('MAX', 2), 10: ('SLT', 2), 11: ('SGE', 2), 12: ('SLE', 2), 13: ('SGT', 2), 14: ('SNE', 2), 15: ('SEQ', 2), 16: ('FRC', 1), 17: ('FLR', 1), 18: ('KIL', 0),
       21: ('DDX', 1), 22: ('DDY', 1), 23: ('TEX', 1), 26: ('RCP', 1), 27: ('RSQ', 1), 28: ('EX2', 1), 29: ('LG2', 1), 32: ('STR', 0), 33: ('SFL', 0), 46: ('DP2A', 3), 47: ('TXL', 2), 56: ('DP2', 2), 57: ('NRM', 1), 58: ('DIV', 2), 59: ('DIVSQ', 2), 61: ('FENCT', 0), 62: ('FENCB', 0)}
X = 'xyzw'
#      place in the chip's memory, length, head word, texture units: unit -> number of coordinates, output
PROG = {'fz': (0xc31fcf40, 320, 0x0f440200, {0: 2}, 'R'), 'cc': (0xc31dc980, 448, 0x0f040200, {0: 2, 1: 3, 2: 2}, 'H'), 'cn': (0xc31dcd00, 352, 0x0f040200, {0: 2, 1: 3}, 'H'), 'fx': (0xc31c7840, 880, 0x0f040700, {0: 2}, 'H')}
class Bad(Exception): pass
def decode(b):
    """own decoder: list of dicts"""
    P = []; o = 0
    while True:
        if o + 16 > len(b): raise Bad('no END bit in the program')
        w = [SW(x) for x in struct.unpack_from('>4I', b, o)]; o += 16; op = w[0] >> 24 & 63
        if w[2] >> 31: raise Bad('jump instruction')
        if op not in OPN: raise Bad('unknown operation %02x' % op)
        n = OPN[op][1]; S = []; k = None
        for q in range(n):
            v = w[1 + q]; S.append(dict(t=v & 3, r=v >> 2 & 63, h=v >> 8 & 1, sw=[v >> 9 + 2 * i & 3 for i in range(4)], neg=v >> 17 & 1, abs=(w[1] >> 29, w[2] >> 18, w[3] >> 18)[q] & 1, mod=w[2] >> 19 + 3 * q & 7))
        if any((w[1 + q] & 3) == 2 for q in range(3) if q < max(n, 1)): k = [SW(x) for x in struct.unpack_from('>4I', b, o)]; o += 16
        P.append(dict(op=OPN[op][0], dst=w[0] >> 1 & 63, h=w[0] >> 7 & 1, setcc=w[0] >> 8 & 1, mask=[c for c in range(4) if w[0] >> 9 + c & 1], attr=w[0] >> 13 & 15, unit=w[0] >> 17 & 15, prec=w[0] >> 22 & 3, none=w[0] >> 30 & 1, sat=w[0] >> 31, cond=w[1] >> 18 & 7, cs=[w[1] >> 21 + 2 * i & 3 for i in range(4)], cr=w[1] >> 30, scale=w[2] >> 28 & 7, flat=w[3] >> 31, idx=w[3] >> 30 & 1, src=S, k=k))
        if w[0] & 1: break
    return P, o
def usedcomp(i, q):
    o = i['op']
    if o in ('MOV', 'MUL', 'ADD', 'MAD', 'MIN', 'MAX', 'SLT', 'SGE', 'SLE', 'SGT', 'SNE', 'SEQ', 'FRC', 'FLR', 'DDX', 'DDY'): return i['mask']
    if o in ('DP3', 'NRM'): return [0, 1, 2]
    if o == 'DP4': return [0, 1, 2, 3]
    if o == 'DP2': return [0, 1]
    if o == 'DP2A': return [0, 1] if q < 2 else [0]
    if o in ('RCP', 'RSQ', 'EX2', 'LG2'): return [0]
    if o in ('DIV', 'DIVSQ'): return i['mask'] if q == 0 else [0]
    raise Bad('operation ' + o)
def static(name, P, size, ref=None):
    """what is wrong with the form (list of texts), number of registers"""
    place, ln, head, units, out = PROG[name]; E = []; regs = 0; have = set(); cc = set(); att = {}; mods = []
    if size > ln: E.append('%d bytes are longer than the place (%d)' % (size, ln))
    elif size > ln - 16: E.append('%d bytes: the last 16 bytes of the place (%d) must stay free for the mark of the exchange' % (size, ln))
    for n, i in enumerate(P):
        w = 'instruction %d (%s): ' % (n, i['op']); inputs = 0
        if i['op'] in ('KIL', 'DDX', 'DDY') and not (ref and any(j['op'] == i['op'] for j in ref)): E.append(w + 'not in the game\'s program')
        if i['cr']: E.append(w + 'second condition register')
        if i['idx']: E.append(w + 'index register')
        if i['prec'] == 3: E.append(w + 'precision 3 is unknown')
        tex = i['op'] in ('TEX', 'TXL')
        for q, s in enumerate(i['src']):
            u = (list(range(units.get(i['unit'], 9))) if q == 0 else [0]) if tex else usedcomp(i, q)
            if tex and i['unit'] not in units: E.append(w + 'texture unit %d' % i['unit']); u = [0]
            if s['t'] == 3: E.append(w + 'source of the kind 3')
            if s['t'] == 1: att.setdefault(i['attr'], set()).update(s['sw'][p] for p in u)
            if s['mod'] not in (0,): mods.append((i['op'], q, s['mod']))
            if s['t'] == 0:
                for p in u:
                    c = s['sw'][p]; key = ('H', s['r'], c) if s['h'] else ('R', s['r'], c)
                    if key not in have: E.append(w + 'reads %s%d.%s, which nobody has set (or another view has destroyed)' % ('RH'[s['h']], s['r'], X[c]))
                regs = max(regs, (s['r'] >> 1 if s['h'] else s['r']) + 1)
        if i['cond'] != 7:
            for c in i['mask']:
                if i['cs'][c] not in cc: E.append(w + 'condition .%s was never set' % X[i['cs'][c]])
                if not i['none'] and (('H' if i['h'] else 'R'), i['dst'], c) not in have and i['cond'] != 0: E.append(w + 'conditional result over a register that was never set')
        if i['setcc']: cc |= set(i['mask'])
        if not i['none']:
            d = i['dst']; regs = max(regs, (d >> 1 if i['h'] else d) + 1)
            for c in i['mask']:
                if i['h']: have -= {('R', d >> 1, (d & 1) * 2 + (c >> 1))}; have.add(('H', d, c))
                else: have -= {('H', 2 * d + (c >> 1), k) for k in ((0, 1) if c % 2 == 0 else (2, 3))}; have.add(('R', d, c))
    for c in range(4):
        if (out, 0, c) not in have: E.append('output %s0.%s is not set at the end' % (out, X[c]))
    if ref:
        ra = {}
        for i in ref:
            for q, s in enumerate(i['src']):
                if s['t'] == 1: ra.setdefault(i['attr'], set()).update(s['sw'][p] for p in ((list(range(units.get(i['unit'], 2))) if q == 0 else [0]) if i['op'] in ('TEX', 'TXL') else usedcomp(i, q)))
        for a in att:
            if a not in ra: E.append('input %d is not read by the game\'s program (the corner program may not write it)' % a)
            elif not att[a] <= ra[a]: E.append('input %d: components %s, the game reads only %s (two-dimensional input)' % (a, ''.join(X[c] for c in sorted(att[a])), ''.join(X[c] for c in sorted(ra[a]))))
    if any((c, 0, k) in have for c in 'R' for k in range(4)) and out == 'H': pass
    return E, max(regs, 1), mods
def src(i, q, p, fn=''):
    """C text of component p of source q"""
    s = i['src'][q]; c = s['sw'][p]
    t = 'rdH(&s, %d, %d)' % (s['r'], c) if s['t'] == 0 and s['h'] else 'rdR(&s, %d, %d)' % (s['r'], c) if s['t'] == 0 else 'in->in[%d][%d]' % (i['attr'], c) if s['t'] == 1 else 'bf(0x%08xu)' % i['k'][c]
    if s['abs']: t = 'fabsf(%s)' % t
    return '-' + t if s['neg'] else t
def gen(P, fn, units, second):
    """program as C function: float o[4] = output register"""
    L = ['static void %s(const In *in, float *oh, float *orr) {' % fn, '    St s; for (int i = 0; i < 16; i++) for (int j = 0; j < 4; j++) s.r[i][j] = 0x7fc07fc0u ^ (u32)(i * 77 + j); for (int j = 0; j < 4; j++) s.cc[j] = 0.f; float t[4], a[4]; (void)a;']
    for n, i in enumerate(P):
        o = i['op']; m = i['mask']; pr = i['prec']
        if o in ('NOP', 'FENCT', 'FENCB'): continue
        S = lambda q, p: src(i, q, p); R = {}
        if o == 'MOV': R = {c: S(0, c) for c in m}
        elif o == 'MUL': R = {c: 'q32((double)(%s) * (%s))' % (S(0, c), S(1, c)) for c in m}
        elif o == 'ADD': R = {c: 'q32((double)(%s) + (%s))' % (S(0, c), S(1, c)) for c in m}
        elif o == 'MAD': R = {c: 'q32(mad(%s, %s, %s))' % (S(0, c), S(1, c), S(2, c)) for c in m}
        elif o in ('MIN', 'MAX'): R = {c: 'f%s_(%s, %s)' % (o.lower(), S(0, c), S(1, c)) for c in m}
        elif o in ('SLT', 'SGE', 'SLE', 'SGT', 'SNE', 'SEQ'): R = {c: '((%s) %s (%s) ? 1.f : 0.f)' % (S(0, c), {'SLT': '<', 'SGE': '>=', 'SLE': '<=', 'SGT': '>', 'SNE': '!=', 'SEQ': '=='}[o], S(1, c)) for c in m}
        elif o == 'FLR': R = {c: 'floorf(%s)' % S(0, c) for c in m}
        elif o == 'FRC': R = {c: 'q32((double)(%s) - floorf(%s))' % (S(0, c), S(0, c)) for c in m}
        elif o in ('DP2', 'DP3', 'DP4', 'DP2A'):
            k = {'DP2': 2, 'DP3': 3, 'DP4': 4, 'DP2A': 2}[o]; L.append('    { double d = q32((double)(%s) * (%s));' % (S(0, 0), S(1, 0)))
            for c in range(1, k): L.append('      d = mad(%s, %s, (float)d); d = q32(d);' % (S(0, c), S(1, c)) if True else '')
            if o == 'DP2A': L.append('      d = q32(d + (double)(%s));' % S(2, 0))
            L.append('      a[0] = (float)d; }'); R = {c: 'a[0]' for c in m}
        elif o == 'EX2': R = {c: 'q32(exp2((double)(%s)))' % S(0, 0) for c in m}
        elif o == 'LG2': R = {c: 'q32(log2((double)(%s)))' % S(0, 0) for c in m}
        elif o == 'RCP': R = {c: 'q32(1. / (double)(%s))' % S(0, 0) for c in m}
        elif o == 'RSQ': R = {c: 'q32(1. / sqrt((double)fabsf(%s)))' % S(0, 0) for c in m}
        elif o == 'DIV': R = {c: 'q32((double)(%s) / (%s))' % (S(0, c), S(1, 0)) for c in m}
        elif o == 'DIVSQ': R = {c: 'q32((double)(%s) / sqrt((double)(%s)))' % (S(0, c), S(1, 0)) for c in m}
        elif o == 'NRM': L.append('    { double l = 1. / sqrt((double)(%s) * (%s) + (double)(%s) * (%s) + (double)(%s) * (%s));' % tuple(S(0, c) for c in (0, 0, 1, 1, 2, 2))); L.append('      a[0] = q32((%s) * l); a[1] = q32((%s) * l); a[2] = q32((%s) * l); a[3] = 0.f; }' % tuple(S(0, c) for c in range(3))); R = {c: 'a[%d]' % c for c in m}
        elif o == 'STR': R = {c: '1.f' for c in m}
        elif o == 'SFL': R = {c: '0.f' for c in m}
        elif o in ('TEX', 'TXL'):
            d = units.get(i['unit'], 2); dep = i['src'][0]['t'] != 1; L.append('    { float c[4] = {%s}; tex(%d, %d, %d, c, a); }' % (', '.join(S(0, k) if k < d else '0.f' for k in range(4)), i['unit'], int(dep), d)); R = {c: 'a[%d]' % c for c in m}
        else: raise Bad('no C for ' + o)
        for c in m:
            e = R[c]; sc = {0: '', 1: '2.f', 2: '4.f', 3: '8.f', 5: '.5f', 6: '.25f', 7: '.125f'}[i['scale']]; e = '(%s) * %s' % (e, sc) if sc else e; e = 'cut(%s, %d)' % (e, pr if o not in ('TEX', 'TXL') or i['h'] or pr else 0); e = 'sat(%s)' % e if i['sat'] else e; L.append('    t[%d] = %s;' % (c, e))
        cond = lambda c: {0: '0', 1: 's.cc[%d] < 0.f', 2: 's.cc[%d] == 0.f', 3: 's.cc[%d] <= 0.f', 4: 's.cc[%d] > 0.f', 5: 's.cc[%d] != 0.f', 6: 's.cc[%d] >= 0.f', 7: '1'}[i['cond']] % (() if i['cond'] in (0, 7) else i['cs'][c])
        if i['cond'] != 7: L.append('    { int k[4] = {%s};' % ', '.join(cond(c) if c in m else '0' for c in range(4)))
        for c in m:
            g = 'if (k[%d]) ' % c if i['cond'] != 7 else ''
            if not i['none']: L.append('    %swr%s(&s, %d, %d, t[%d]);' % (g, 'RH'[i['h']], i['dst'], c, c))
        for c in m:
            g = 'if (k[%d]) ' % c if i['cond'] != 7 else ''
            if i['setcc']: L.append('    %ss.cc[%d] = %s;' % (g, c, 't[%d]' % c if i['none'] or not i['h'] else 'q16(t[%d])' % c))
        if i['cond'] != 7: L.append('    }')
    L += ['    for (int c = 0; c < 4; c++) { oh[c] = rdH(&s, 0, c); orr[c] = rdR(&s, 0, c); }', '}']; return '\n'.join(L)
TEXC = r'''
static void newv(int unit, int dep, float *v);
static void tex(int unit, int dep, int dim, const float *c0, float *v) {
    float c[4]; for (int k = 0; k < 4; k++) c[k] = isnan(c0[k]) ? bf(0x7fc00000u) : c0[k] == 0.f ? 0.f : c0[k];      /* not a number: one place, the sign does not count */
    if (!run2) {
        for (int i = 0; i < nfe; i++) if (fe[i].unit == unit && !memcmp(fe[i].c, c, 16)) { memcpy(v, fe[i].v, 16); return; }      /* same place: same colour */
        Fe *f = &fe[nfe++]; f->unit = unit; f->dep = dep; f->dim = dim; memcpy(f->c, c, 16); newv(unit, dep, f->v); memcpy(v, f->v, 16); return;
    }
    int b = -1; double bd = 1e30; for (int i = 0; i < nfe; i++) if (fe[i].unit == unit) { double d = 0; for (int k = 0; k < dim; k++) { double e = fb(fe[i].c[k]) == fb(c[k]) ? 0. : fabs((double)fe[i].c[k] - c[k]); if (isnan(e)) e = (isnan(fe[i].c[k]) && isnan(c[k])) ? 0. : 1e20; if (e > d) d = e; } if (d < bd) { bd = d; b = i; } }
    if (b >= 0 && bd <= CTOL) { if (bd > cdif) cdif = bd; memcpy(v, fe[b].v, 16); return; }
    miss++; for (int k = 0; k < 4; k++) v[k] = q16((float)rn(1021) / 1020.f);
}
'''
DOM = {}
# depth copy: all 2^24 values of the depth picture (exponent, two bytes of the mantissa); fourth byte = stencil. The game's depth lies between 0 (far, also the cleared value) and 1, the weapon in the hand
# is drawn with the depth range 1 .. 1e19 (0x394, 0x398 in frame1..3): so the exponent byte is be at most; values above are calculated too, but counted as 'special'
DOM['fz'] = r'''
static u32 zi; static void newv(int unit, int dep, float *v) { v[0] = q32((zi >> 8 & 255) / 255.); v[1] = q32((zi & 255) / 255.); v[2] = q32((rnd() & 255) / 255.); v[3] = q32((zi >> 16) / 255.); }
static void cases(void) { In in; memset(&in, 0, sizeof in); in.in[4][0] = .25f; in.in[4][1] = .75f; for (zi = 0; zi < 1u << 24; zi += STEP) { one(&in, zi, zi >> 16 > 0xbe ? 1 : 0); } }
'''
# colour correction: per channel colour (256 values, decoded) and glow (all numbers of 16 bits), channels independent of each other
DOM['cc'] = r'''
static u16 gl[3]; static float co[3]; static float lut[4];
static void newv(int unit, int dep, float *v) { if (unit == 2 || GLOWONLY) { for (int k = 0; k < 3; k++) v[k] = GLOWONLY && unit == 0 ? from16(gl[k]) : co[k]; v[3] = (rnd() & 255) / 255.f; } else { for (int k = 0; k < 3; k++) v[k] = from16(gl[k]); v[3] = from16(rnd()); }
    if (unit == 1) for (int k = 0; k < 4; k++) v[k] = lut[k]; }
static float srgb(int i) { double c = i / 255.; return (float)(c <= .04045 ? c / 12.92 : pow((c + .055) / 1.055, 2.4)); }
static void cases(void) { In in; memset(&in, 0, sizeof in); in.in[4][0] = .25f; in.in[4][1] = .75f; float S[256]; for (int i = 0; i < 256; i++) S[i] = srgb(i);
    for (int pass = 0; pass < (GLOWONLY ? 1 : 256); pass += CSTEP) for (u32 g = 0; g < 65536; g++) {          /* every colour with every glow, in all three channels */
        gl[0] = g; gl[1] = g * 40503u + pass; gl[2] = 65535 - (u16)(g * 257u); co[0] = S[pass]; co[1] = S[(pass + 85) & 255]; co[2] = S[(pass + 170) & 255]; for (int k = 0; k < 4; k++) lut[k] = (rnd() & 255) / 255.f; int sp = 0; for (int k = 0; k < 3; k++) sp |= (gl[k] & 0x7c00) == 0x7c00; one(&in, g | pass << 16, sp); }
    for (u32 n = 0; n < RAND; n++) { for (int k = 0; k < 3; k++) { gl[k] = rnd() >> 20; co[k] = rnd() & 1 ? S[rn(256)] : from16(rnd() >> 20 & 0x7fff); } for (int k = 0; k < 4; k++) lut[k] = rnd() & 1 ? (rnd() & 255) / 255.f : from16(rnd() >> 20); int sp = 0; for (int k = 0; k < 3; k++) sp |= (gl[k] & 0x7c00) == 0x7c00 || !isfinite(co[k]) || !isfinite(lut[k]); one(&in, n, sp); } }
'''
DOM['cn'] = DOM['cc']
# edge smoothing: 5 brightnesses (4 = mean of 4 texels: k/1020, middle = one texel k/255), then 4 dependent reads with free colours
DOM['fx'] = r'''
static float lu[5]; static int nd; static float hi, lo; static double ox[4], oy[4]; static int near_;
static float nb(float x) { u16 h = to16(x); int d = (int)rn(5) - 2; if (h + d < 0 || h + d > 0x3c04) d = 0; return from16(h + d); }
static void newv(int unit, int dep, float *v) {
    if (!dep) { int k = nd++; (void)k; }
    for (int k = 0; k < 4; k++) v[k] = q16((float)rn(256) / 255.f);
    if (dep) { switch (near_) { case 0: v[3] = q16((float)rn(1021) / 1020.f); break; case 1: v[3] = nb(hi); break; case 2: v[3] = nb(lo); break; default: v[3] = rnd() & 1 ? hi : lo; } }
}
/* which of the five direct reads is it: from the coordinates */
static void pre(const In *in) { nfe = 0; static const int q[5][3] = {{4, 2, 1}, {4, 0, 3}, {4, 0, 1}, {4, 2, 3}, {5, 0, 1}};
    for (int k = 0; k < 5; k++) { Fe *f = &fe[nfe++]; f->unit = 0; f->dep = 0; f->dim = 2; f->c[0] = in->in[q[k][0]][q[k][1]]; f->c[1] = in->in[q[k][0]][q[k][2]]; f->c[2] = f->c[3] = 0; for (int c = 0; c < 3; c++) f->v[c] = q16((float)rn(256) / 255.f); f->v[3] = lu[k]; } }
static In in;
static void place(void) { int x = rn(SW_), y = rn(SH_); double px = (x + .5) / SW_, py = (y + .5) / SH_; float rx = 1.f / SW_, ry = 1.f / SH_; memset(&in, 0, sizeof in);
    in.in[4][0] = q32(px - .5 * rx); in.in[4][1] = q32(py - .5 * ry); in.in[4][2] = q32(px + .5 * rx); in.in[4][3] = q32(py + .5 * ry); in.in[5][0] = q32(px); in.in[5][1] = q32(py);
    in.in[6][0] = q32((double)rx * -.33f); in.in[6][1] = q32((double)ry * -.33f); in.in[6][2] = q32((double)rx * .33f); in.in[6][3] = q32((double)ry * .33f); in.in[7][0] = q32(rx * -2.); in.in[7][1] = q32(ry * -2.); in.in[7][2] = q32(rx * 2.); in.in[7][3] = q32(ry * 2.); }
static const float ST512 = 0.001953125f;
static void roles(float mx, float mn, float M) {      /* the four brightnesses with the given largest and smallest value (the first one is raised by 1/512 in the program), any order */
    int p = rn(4), q = (p + 1 + rn(3)) & 3; for (int k = 0; k < 4; k++) lu[k] = k == p ? mx : k == q ? mn : rnd() & 1 ? mn + (mx - mn) * (rn(1025) / 1024.f) : rnd() & 1 ? mx : mn;
    for (int k = 0; k < 4; k++) { if (k == 0) lu[k] = lu[k] >= ST512 ? q32((double)lu[k] - ST512) : lu[k]; lu[k] = q16(lu[k]); } lu[4] = q16(M); hi = mx; lo = mn; near_ = rnd() & 3; place(); }
static void cases(void) { u64 id = 0;
    for (int i = 0; i <= 1020; i++) for (int j = 0; j <= i; j++) { int d = abs(4 * (i - j) - i); int full = d <= 12;
        for (int m = 0; m < 256; m += full ? 1 : MSTEP + rn(MSTEP)) { roles(i / 1020.f, j / 1020.f, m / 255.f); one(&in, id++, 0); } }
    for (u32 n = 0; n < RAND; n++) { for (int k = 0; k < 5; k++) lu[k] = n & 1 ? q16((float)rn(1021) / 1020.f) : from16(rn(0x3c01)); if (n & 2) { int b = to16(lu[0]); for (int k = 1; k < 5; k++) { int h = b + (int)rn(9) - 4; lu[k] = from16(h < 0 ? 0 : h > 0x3c00 ? 0x3c00 : h); } } if (n & 4) lu[rn(5)] = lu[rn(5)]; if (n % 16 == 9) { for (int k = 1; k < 5; k++) lu[k] = lu[0]; }
        hi = lo = lu[1]; for (int k = 0; k < 4; k++) { if (lu[k] > hi) hi = lu[k]; if (lu[k] < lo) lo = lu[k]; } near_ = rnd() & 3; place(); one(&in, id++, 0); }
    /* near the limit 4 * (largest - smallest) = largest with any numbers of 16 bits */
    for (u32 n = 0; n < RAND; n++) { float mx = from16(1 + rn(0x3c00)); int h = to16(mx * .75f) + (int)rn(7) - 3; float mn = from16(h < 0 ? 0 : h); roles(mx, mn, n & 1 ? mn + (mx - mn) * (rn(4097) / 4096.f) : from16(rn(0x3c01))); one(&in, id++, 0); }
}
'''
MAIN = r'''
#define NO %d
static u64 nn, ns, bad, badsp, nmiss; static double mxd, mxd2; static u64 ulp[6], tiny; static double relmax; static int shown;
static void refp(const In *, float *, float *); static void newp(const In *, float *, float *);
#if defined(FXPRE)
static void pre(const In *in);
#endif
static void one(const In *in, u64 id, int special) {
    float ah[4], ar[4], bh[4], br[4]; nfe = 0; run2 = 0; miss = 0;
#if defined(FXPRE)
    pre(in);
#endif
    refp(in, ah, ar); run2 = 1; newp(in, bh, br); float *a = OUTR ? ar : ah, *b = OUTR ? br : bh; nn++; ns += special; int df = 0; double d = 0;
    for (int c = 0; c < 4; c++) { if (fb(a[c]) == fb(b[c]) || (isnan(a[c]) && isnan(b[c])) || a[c] == b[c]) continue; df = 1;
        if (OUTR) { long long u = llabs((long long)fb(a[c]) - (long long)fb(b[c])); double r = fabs((double)a[c] - b[c]) / fabs((double)a[c]); if (!special) { if (fabs((double)a[c]) < 1e-30 && fabs((double)b[c]) < 1e-30) { tiny += c == 0; continue; } if (r > relmax || isnan(r)) relmax = r; ulp[u > 5 ? 5 : u] += c == 0; } }
        double e = fabs((double)sat(a[c]) - sat(b[c])) * 255.; if (isnan(e)) e = 255.; if (e > d) d = e; }
    if (df) { if (special) { badsp++; if (d > mxd2) mxd2 = d; } else { bad++; if (d > mxd) mxd = d; if (miss) nmiss++; }
        if (shown < NO && !(OUTR && !special)) { shown++; printf("  example%%s: case %%llx game (%%.9g %%.9g %%.9g %%.9g) new (%%.9g %%.9g %%.9g %%.9g)%%s reads:", special ? " (special)" : "", (unsigned long long)id, a[0], a[1], a[2], a[3], b[0], b[1], b[2], b[3], miss ? " other coordinates" : ""); for (int i = 0; i < nfe && i < 10; i++) printf(" %%d(%%.7g,%%.7g)=%%.6g/%%.6g", fe[i].unit, fe[i].c[0], fe[i].c[1], fe[i].v[0], fe[i].v[3]); printf("\n"); } }
}
int main(void) { cases(); printf("JSON {\"n\": %%llu, \"special\": %%llu, \"bad\": %%llu, \"badspecial\": %%llu, \"steps\": %%.6g, \"stepsspecial\": %%.6g, \"coord\": %%.6g, \"othercoord\": %%llu, \"ulp\": [%%llu, %%llu, %%llu, %%llu, %%llu], \"rel\": %%.4g, \"tiny\": %%llu}\n", (unsigned long long)nn, (unsigned long long)ns, (unsigned long long)bad, (unsigned long long)badsp, mxd, mxd2, cdif, (unsigned long long)nmiss, (unsigned long long)ulp[1], (unsigned long long)ulp[2], (unsigned long long)ulp[3], (unsigned long long)ulp[4], (unsigned long long)ulp[5], isfinite(relmax) ? relmax : 9e9, (unsigned long long)tiny); return 0; }
'''
MODELS = [('cut off, product rounded', '-DTR=1 -DFM=0 -DFZ=1 -DNM=0'), ('rounded, product rounded', '-DTR=0 -DFM=0 -DFZ=1 -DNM=0'), ('cut off, one step', '-DTR=1 -DFM=1 -DFZ=1 -DNM=1'), ('rounded, one step, denormals', '-DTR=0 -DFM=1 -DFZ=0 -DNM=1')]
def orig(name):
    import pbsets; return pbsets.orig(PROG[name][0], PROG[name][1])
def numeric(name, ref, new, quick=0, w=960, h=720, tag='a', show=2):
    """C test of two programs (lists of decode()); list of (model, result)"""
    units = PROG[name][3]; d = {'STEP': 17 if quick else 1, 'CSTEP': 16 if quick else 1, 'RAND': 300000 if quick else 12000000, 'MSTEP': 64 if quick else 8, 'GLOWONLY': int(name == 'cn'), 'SW_': w, 'SH_': h, 'OUTR': int(PROG[name][4] == 'R'), 'CTOL': '2e-6'}
    if name == 'fx': d['FXPRE'] = 1
    c = ''.join('#define %s %s\n' % x for x in d.items()) + '#include "fpeq.h"\n' + TEXC + MAIN.split('int main')[0].replace('%d', str(show), 1).replace('%%', '%') + DOM[name] + gen(ref, 'refp', units, 0) + '\n' + gen(new, 'newp', units, 1) + '\n' + 'int main' + MAIN.split('int main')[1].replace('%%', '%')
    f = 'x_%s_%s' % (name, tag); open(HERE + f + '.c', 'w', newline='\n').write(c); W = HERE.replace('C:/', '/mnt/c/')
    s = 'cd %s && ' % W + ' && '.join('gcc -O2 -w -ffp-contract=off -fno-fast-math %s -o /tmp/%s_%d %s.c -lm' % (m[1], f, k, f) for k, m in enumerate(MODELS)) + ' && for k in %s; do echo MODEL $k; /tmp/%s_$k; done; rm -f %s' % (' '.join(str(k) for k in range(len(MODELS))), f, ' '.join('/tmp/%s_%d' % (f, k) for k in range(len(MODELS))))
    r = subprocess.run(['wsl', '-e', 'sh', '-c', s], capture_output=True, text=True, stdin=subprocess.DEVNULL, env={**os.environ, 'MSYS_NO_PATHCONV': '1'}); O = []; ex = []
    if r.returncode or 'JSON' not in r.stdout: raise SystemExit('C test failed: ' + r.stdout[-1500:] + r.stderr[-1500:])
    for l in r.stdout.splitlines():
        if l.startswith('MODEL'): k = int(l.split()[1])
        elif l.startswith('JSON'): O.append((MODELS[k][0], json.loads(l[5:])))
        else: ex.append((k, l))
    os.remove(HERE + f + '.c'); return O, ex
def readform(a, name):
    from fx import asm
    if a == '-': return asm(sys.stdin.read())
    if ':' in a and not os.path.exists(a):
        p = a.split(':'); M = __import__(p[0]); v = getattr(M, p[1]); v = v() if callable(v) else v
        if isinstance(v, dict): v = v[[k for k in v if k.startswith(p[2])][0]]
        return asm(v) if isinstance(v, str) else v
    b = open(a, 'rb').read()
    try: t = b.decode('ascii'); return asm(t) if re.search(r'[A-Z]{3}', t) and '\n' in t.strip() else b
    except UnicodeDecodeError: return b
def simcheck(name, new):
    """both recorded pictures in the simulator"""
    from fx import fnv; f = HERE + 'x_%s_sim.fp' % name; open(f, 'wb').write(new); R = []
    for rec in ('frame2', 'frame3'):
        s = 'cd @BO3_WSL@/build/wf2/sim && sh run.sh ../../../logs/snap/%s/frame.cmd -fp %016x=../attack_post/fp/x_%s_sim.fp' % (rec, fnv(orig(name)), name); r = subprocess.run(['wsl', '-e', 'sh', '-c', s], capture_output=True, text=True, stdin=subprocess.DEVNULL); R.append((rec, [l for l in r.stdout.splitlines() if 'RESULT' in l or 'not found' in l][-4:] or r.stdout[-600:] + r.stderr[-300:]))
    os.remove(f); return R
def check(name, new, w=960, h=720, quick=0, sim=0, quiet=0, tag='a'):
    """True / False and the line of the result"""
    r = orig(name); ref, n = decode(r); assert n == PROG[name][1]; new = bytes(new); P, size = decode(new); E, regs, mods = static(name, P, size, ref); _, rr, rm = static(name, ref, n - 16, None)
    say = (lambda *a: None) if quiet else print; say('%s: %d instructions (game %d), %d of %d bytes, %d registers (game %d)' % (name, len(P), len(ref), size, PROG[name][1], regs, rr))
    if sorted(set(mods)) != sorted(set(rm)): E.append('modifiers of the sources %s, in the game %s' % (sorted(set(mods)), sorted(set(rm))))
    for e in E: say('  FORM:', e)
    if [e for e in E if 'must stay free' not in e]: return False, 'NOT EQUAL (wrong form: %s)' % E[0], regs
    O, ex = numeric(name, ref, P, quick, w, h, tag); ok = True; st = 0; co = 0; stx = ''
    for m, o in O:
        say('  %-32s %11d cases, different %d (special cases (cannot happen / inf / nan): %d of %d), largest difference %.4g of 255 (%.4g)%s, coordinates of the reads by up to %.3g%s' % (m, o['n'], o['bad'], o['badspecial'], o['special'], o['steps'], o['stepsspecial'], ', last bits 1:%d 2:%d 3:%d 4:%d more:%d, relative %.3g (%d values below 1e-30 not counted)' % (*o['ulp'], o['rel'], o['tiny']) if PROG[name][4] == 'R' else '', o['coord'], ', other coordinates in %d cases' % o['othercoord'] if o['othercoord'] else ''))
        st = max(st, o['steps']); co = max(co, o['coord']); ok &= (o['bad'] == 0) if PROG[name][4] == 'H' else (o['rel'] <= 6e-7 and o['ulp'][4] == 0)
    for k, l in ex[:6]: say('  [%s]%s' % (MODELS[k][0], l))
    if sim:
        for rec, l in simcheck(name, new): l = [x for x in l if 'RESULT' in x] or [str(l)[-300:]] if isinstance(l, list) else [str(l)[-300:]]; say('  simulator', rec, l[-1]); stx += ', simulator %s: %s' % (rec, 'the same' if 'RESULT: all picture memories are the same' in l[-1] else l[-1].split('RESULT:')[-1].strip()[:120])
    sp = max(o['badspecial'] for m, o in O); mx = max(o['rel'] for m, o in O); return ok, ('EQUAL for all inputs' if ok and mx == 0 else 'EQUAL up to the last bits (relative %.2g, less than 5 units of 2^-23)' % mx if ok else 'NOT EQUAL') + ', largest difference %.4g of 255, coordinates %.2g' % (st, co) + (', BUT %s different for inputs that cannot happen%s' % (sp, '' if name == 'fz' else ' or are inf / nan') if sp else '') + stx, regs
def frompart(p):
    """{name: bytes} of the programs in a fixp.S (or of the part file)"""
    if p.endswith('.json'): J = json.load(open(p)); q = [f for v in J['parts'].values() for f in v['files'] if 'fixp' in f][0]; p = q if ':' in q else '@BO3@/' + q
    D = {}; n = None
    for l in open(p):
        m = re.match(r'# (fz|cc|cn|fx)\s*$', l)
        if m: n = m[1]; D[n] = b''
        elif n and l.strip().startswith('.long'): D[n] += b''.join(struct.pack('>I', int(x, 0)) for x in l.split('#')[0].replace('.long', '').split(','))
    return D
if __name__ == '__main__':
    A = sys.argv[1:]; sys.argv = ['x']; o = {'-w': 960, '-h': 720}; fl = [a for a in A if a in ('-sim', '-quick')]; A = [a for a in A if a not in fl]
    for k in list(o):
        if k in A: i = A.index(k); o[k] = int(A[i + 1]); del A[i:i + 2]
    if not A: print(__doc__); raise SystemExit(2)
    L = frompart(A[1]).items() if A[0] == 'part' else [(A[0], readform(A[1], A[0]))]; allok = True
    for n, b in L: ok, t, regs = check(n, b, o['-w'], o['-h'], '-quick' in fl, '-sim' in fl); allok &= ok; print('RESULT %s: %s' % (n, t))
    raise SystemExit(0 if allok else 1)
