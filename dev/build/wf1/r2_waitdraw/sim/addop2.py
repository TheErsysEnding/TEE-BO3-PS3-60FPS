import re
N = [(11, 'hgt', 0x258), (11, 'hlgt', 0x2D8), (11, 'heq', 0x3D8), (8, 'hgti', 0x4F), (8, 'hlgti', 0x5F), (11, 'mpy', 0x3C4), (8, 'xorhi', 0x45), (11, 'rotqbybi', 0x1CC), (11, 'absdb', 0x53), (11, 'avgb', 0xD3), (11, 'sumb', 0x253)]
h = open('spudec.h').read(); have = set(re.findall(r'I_(\w+),', h.split('\n')[0]))
for w, n, op in N:
    if n in have: print('have', n); continue
    h = h.replace(', I_n };', ', I_%s, I_n };' % n); L = h.split('\n'); L[1] = L[1].replace(' };', ', "%s" };' % n); h = '\n'.join(L); i = h.rindex('};'); h = h[:i] + ' {%d, 0x%x, I_%s},\n' % (w, op, n) + h[i:]
open('spudec.h', 'w', newline='\n').write(h)
c = open('spu.c').read()
c = c.replace('case I_xor: case I_nand:', 'case I_xor: case I_hgt: case I_hlgt: case I_heq: case I_mpy: case I_rotqbybi: case I_absdb: case I_avgb: case I_sumb: case I_nand:', 1)
c = c.replace('        case I_nand: T->m', '''        case I_hgt: if ((i32)P(A) > (i32)P(B)) { why = 3; snprintf(C->msg, sizeof C->msg, "spu: the program stopped itself (hgt) at %x", pc); } break;
        case I_hlgt: if (P(A) > P(B)) { why = 3; snprintf(C->msg, sizeof C->msg, "spu: the program stopped itself (hlgt) at %x", pc); } break;
        case I_heq: if (P(A) == P(B)) { why = 3; snprintf(C->msg, sizeof C->msg, "spu: the program stopped itself (heq) at %x", pc); } break;
        case I_hgti: if ((i32)P(A) > I) { why = 3; snprintf(C->msg, sizeof C->msg, "spu: the program stopped itself (hgti) at %x", pc); } break;
        case I_hlgti: if (P(A) > (u32)I) { why = 3; snprintf(C->msg, sizeof C->msg, "spu: the program stopped itself (hlgti) at %x", pc); } break;
        case I_mpy: FW v.sw[i] = (i32)(i16)A.w[i] * (i16)B.w[i]; *T = v; break;
        case I_xorhi: FH v.h[i] = A.h[i] ^ (u16)I; *T = v; break;
        case I_absdb: FB v.b[i] = A.b[i] > B.b[i] ? A.b[i] - B.b[i] : B.b[i] - A.b[i]; *T = v; break;
        case I_avgb: FB v.b[i] = (A.b[i] + B.b[i] + 1) >> 1; *T = v; break;
        case I_nand: T->m''', 1)
open('spu.c', 'w', newline='\n').write(c)
