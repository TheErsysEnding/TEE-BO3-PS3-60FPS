import re
N = [('nand', 0xC9), ('eqv', 0x249), ('clgtb', 0x2D0), ('fsmb', 0x1B6), ('fsmh', 0x1B5), ('gbb', 0x1B2), ('gbh', 0x1B1), ('shlh', 0x5F), ('roth', 0x5C), ('rothi', 0x7C), ('rothm', 0x5D), ('rotmah', 0x5E), ('mpyhha', 0x346), ('mpyhhau', 0x34E), ('fcmeq', 0x3CA), ('cntb', 0x2B4), ('fscrrd', 0x398), ('fscrwr', 0x3BA)]
h = open('spudec.h').read()
for n, op in N:
    if 'I_%s,' % n in h: continue
    h = h.replace(', I_n };', ', I_%s, I_n };' % n); h = re.sub(r'("xswd"(?:, "\w+")*)', lambda m: m.group(1) + ', "%s"' % n, h, 1); i = h.rindex('};'); h = h[:i] + ' {11, 0x%x, I_%s},\n' % (op, n) + h[i:]
open('spudec.h', 'w', newline='\n').write(h)
c = open('spu.c').read()
c = c.replace('case I_xor: q[0] = s->a; q[1] = s->b; return 2;', 'case I_xor: case I_nand: case I_eqv: case I_clgtb: case I_shlh: case I_roth: case I_rothm: case I_rotmah: case I_fcmeq: q[0] = s->a; q[1] = s->b; return 2;\n    case I_mpyhha: case I_mpyhhau: q[0] = s->a; q[1] = s->b; q[2] = s->t; return 3;')
c = c.replace('case I_shlhi: case I_rothmi: case I_rotmahi: s->lat = 4; break;', 'case I_shlhi: case I_rothmi: case I_rotmahi: case I_shlh: case I_roth: case I_rothi: case I_rothm: case I_rotmah: case I_cntb: s->lat = 4; break;\n        case I_fsmb: case I_fsmh: case I_gbb: case I_gbh: s->pipe = 1; s->lat = 4; break; case I_mpyhha: case I_mpyhhau: s->lat = 7; break;')
c = c.replace('        case I_nor: T->m', '''        case I_nand: T->m = _mm_xor_si128(_mm_and_si128(A.m, B.m), _mm_set1_epi32(-1)); break;
        case I_eqv: T->m = _mm_xor_si128(_mm_xor_si128(A.m, B.m), _mm_set1_epi32(-1)); break;
        case I_clgtb: FB v.b[i] = -(A.b[i] > B.b[i]); *T = v; break;
        case I_fsmb: n = P(A); FB v.b[i] = -(n >> i & 1); *T = v; break;
        case I_fsmh: n = P(A); FH v.h[i] = -(n >> i & 1); *T = v; break;
        case I_gbb: n = 0; FB n |= (A.b[i] & 1) << i; *T = Z; P(*T) = n; break;
        case I_gbh: n = 0; FH n |= (A.h[i] & 1) << i; *T = Z; P(*T) = n; break;
        case I_shlh: FH { n = B.h[i] & 31; v.h[i] = n > 15 ? 0 : A.h[i] << n; } *T = v; break;
        case I_roth: FH { n = B.h[i] & 15; v.h[i] = n ? A.h[i] << n | A.h[i] >> (16 - n) : A.h[i]; } *T = v; break;
        case I_rothi: n = I & 15; FH v.h[i] = n ? A.h[i] << n | A.h[i] >> (16 - n) : A.h[i]; *T = v; break;
        case I_rothm: FH { n = -B.h[i] & 31; v.h[i] = n > 15 ? 0 : A.h[i] >> n; } *T = v; break;
        case I_rotmah: FH { n = -B.h[i] & 31; v.sh[i] = A.sh[i] >> (n > 15 ? 15 : n); } *T = v; break;
        case I_mpyhha: FW T->sw[i] += (A.sw[i] >> 16) * (B.sw[i] >> 16); break;
        case I_mpyhhau: FW T->w[i] += (A.w[i] >> 16) * (B.w[i] >> 16); break;
        case I_fcmeq: { const __m128 m = _mm_castsi128_ps(_mm_set1_epi32(0x7fffffff)); T->f = _mm_cmpeq_ps(_mm_and_ps(A.f, m), _mm_and_ps(B.f, m)); break; }
        case I_cntb: FB v.b[i] = __builtin_popcount(A.b[i]); *T = v; break;
        case I_fscrrd: *T = Z; break; case I_fscrwr: break;
        case I_nor: T->m''', 1)
c = c.replace('case I_wrch: case I_stop: case I_heqi: return 0;', 'case I_wrch: case I_stop: case I_heqi: case I_fscrwr: return 0;')
open('spu.c', 'w', newline='\n').write(c)
