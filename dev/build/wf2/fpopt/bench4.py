"""bench4.py set[,set] [rounds] [scene]: third series of test programs (runner of src/fpbench.py): small blocks of instructions, each four times with a fence (FENCT) between, so the result is (cycles of one block) * 4.
bench4.py list [set ...] = print only (offline).  Sets: s1 s2 s3 s4 s5 s6 (16 to 18 programs each)"""
import sys
src = open('@BO3@/src/fpbench.py', encoding='utf8').read()
cut = src.index('def variants(names):')
more = r'''
F_ = ins('FENCT', 'R0', no=1)
def P(t):
    """'mad R2.xyz R2 R3 -R4; tex H10 T0; mul:x H4 H4 {1.5 .5 .25 2}.xxxx' -> instructions; :x 16 bit, :s sat, :2 times 2"""
    o = []
    for q in t.split(';'):
        w = re.findall(r'\{[^}]*\}(?:\.\w+)?|[^\s{}]+', q); op, _, fl = w[0].partition(':'); S_ = []
        for s in w[2:]:
            if s[0] == '{': n, _, sw = s[1:].partition('}'); S_.append((sw or '.xyzw', tuple(float(v) for v in n.split())))
            elif s[0] == 'T' or s[:2] == '-T': S_.append(s.replace('T', 'TEX', 1))
            else: S_.append(s)
        o.append(ins(op.upper(), w[1], *S_, p=1 if 'x' in fl else 0, sat=1 if 's' in fl else 0, sc=1 if '2' in fl else 0, npc=1 if 'n' in fl else 0))
    return o
import re
def block(n, *L):
    S[n] = {t: [F_] + (P(t) + [F_]) * 4 if t[0] != '#' else [F_] * 5 for t in ('#nur Zaeune',) + L}
A1 = 'mad R2 R2 R3 R4'; M1 = 'mul R2 R2 R3'
block('s1', A1, '; '.join([A1] * 2), '; '.join([A1] * 3), '; '.join([A1] * 4), 'mad R2.x R2 R3 R4', 'mad R2.x R2 R3 R4; mad R2.x R2 R3 R4', 'mad R2.xyz R2 R3 R4', 'mad R2.xyz R2 R3 R4; mad R2.xyz R2 R3 R4', M1, '; '.join([M1] * 2), '; '.join([M1] * 3), '; '.join([M1] * 4),
 'mad R2 R2 R3 R4; mad R5 R5 R3 R4', 'mad R2 R2 R3 R4; mad R5 R5 R6 R1', 'mul R2 R2 R3; add R2 R2 R4', 'mul R2 R2 R3; mul R4 R4 R5', 'mul R2 R2 R3; mad R2 R2 R4 R5', 'mad R2 R2 R4 R5; mul R2 R2 R3')
block('s2', 'nrm:x H4.xyz H4', 'nrm:x H4.xyz H4; mad R3 R3 R4 R5', 'mad R3 R3 R4 R5; nrm:x H4.xyz H4', 'mad:x H4 H4 H6 H8; nrm:x H4.xyz H4', 'mul:x H4 H4 H6; nrm:x H4.xyz H4', 'nrm:x H4.xyz H4; mul R3 R3 R4', 'nrm:x H4.xyz H4; mul:x H4 H4 H6', 'mul R3 R3 R4; nrm:x H4.xyz H4', 'nrm:x H4.xyz H4; mul:x H4 H4 H4',
 'tex H10 T0', 'tex H10 T0; mad R2 R2 R3 R4', 'tex H10 T0; mul R2 R2 R3', 'mul R2 R2 R3; tex H10 T0', 'mul R2 R2 R3; tex H10 R2', 'tex H10 R2; mul R2 R2 R3', 'tex H10 T0; mul:x H10 H10 H6', 'mul R2 R2 R3; tex H10 R2; mul:x H10 H10 H6')
block('s3', 'div R2.xyz R2 R3.x', 'div R2.xyz R2 R3.x; mad R5 R5 R3 R4', 'div R2.xyz R2 R3.x; mul R2.xyz R2 R3', 'mul R2.xyz R2 R3; div R2.xyz R2 R3.x', 'dp3 R2.w R2 R2; divsq R2.xyz R2 R2.w', 'dp3 R2.w R2 R2; divsq R2.xyz R2 R2.w; mul R2.xyz R2 R3', 'rcp R2.w R2.w; mul R2.xyz R2 R3', 'mul R2.xyz R2 R3; rcp R2.w R2.w', 'ex2 R2.w R2.w; mul R2.xyz R2 R3', 'mul R2.xyz R2 R3; ex2 R2.w R2.w', 'rcp R2.w R2.w; mul R2.xyz R2 R3; ex2 R2.w R2.w; mul R2.xyz R2 R3',
 'rcp R2.w R2.w; mad R2.xyz R2 R3 R4; ex2 R2.w R2.w; mad R2.xyz R2 R3 R4', 'rcp R2.w R2.w; mad R2.xyz R2 R3 R4', 'mad R2.xyz R2 R3 R4; ex2 R2.w R2.w', 'rcp R2.w R2.w; ex2 R2.w R2.w', 'rcp R2.x R2.x; rcp R2.y R2.y', 'rcp R2.w R2.w; dp3 R3.w R2 R3')
block('s4', 'mul R2.xyz R2 R3; mul R2.w R2 R3', 'mul R2.xyz R2 R3; mul R2.w R2 R3; mul R2.xyz R2 R3', 'mul R2.xyz R2 R3; mul R2.w R2 R3; mul R2.xyz R2 R3; mul R2.w R2 R3', 'mul R2.x R2 R3; mul R2.y R2 R3; mul R2.z R2 R3', 'mul R2.x R2 R3; mul R2.y R2 R3; mul R2.z R2 R3; mul R2.w R2 R3', 'mul R2.xy R2 R3; mul R2.zw R2 R3; mul R2.xy R2 R3; mul R2.zw R2 R3', 'mul R2.x R2 R3; mul R2.x R2 R3; mul R2.x R2 R3', 'mul R2.x R2 R3; mul R3.x R2 R3; mul R4.x R2 R3; mul R5.x R2 R3',
 'mul R4.xyz R2 R3; mul R5.w R2 R3; mul R6.xyz R2 R3; mul R1.w R2 R3', 'mul R2.xyz R2 R3; add R2.w R2 R3; mul R2.xyz R2 R3; add R2.w R2 R3', 'dp3 R2.w R2 R3; mul R2.xyz R2 R3; dp3 R2.w R2 R3; mul R2.xyz R2 R3', 'mul R2.xyz R2 R3; mul R2.w R2 R3; tex H10 T0; mul R2.xyz R2 R3; mul R2.w R2 R3', 'tex H10 T0; mul R2.xyz R2 R3; mul R2.w R2 R3', 'mul R2.w R2 R3; tex H10 T0; mul R2.xyz R2 R3; mul R2.w R2 R3', 'mul:x H4.w H4 H6; nrm:x H4.xyz H4; mul:x H4.xyz H4 H6; mul:x H4.w H4 H6', 'mul R2.xzw R2 R3; mul R2.y R2 R3; mul R2.xw R2 R3; mul R2.yz R2 R3', 'mul R2.yzw R2 R3; mul R2.x R2 R3; mul R2.yzw R2 R3; mul R2.x R2 R3')
block('s5', 'mul R2 R2 T0', 'mul R2 R2 T0; mul R2 R2 T0', 'mul R2 R2 T0; mul R2 R2 T1', 'mul R2 R2 T0; mul R2 R2 R3', 'mul R2 R2 R3; mul R2 R2 T0', 'mad R2 R3 T0 R2', 'mad R2 R3 T0 R4', 'mad R2 R3.x T0 R2; mul R2 R2 R3', 'mov R2 T0; mov R3 T1', 'mov R2.xyz T0; mov R2.w T1', 'mov R2.xyz T0; mov R2.w T0', 'mov R2.xyz T0; mul R2.w R2 R3', 'tex H10 T0; mul R2 R2 T1', 'tex H10 T0; mul R2 R2 T0', 'nrm:x H4.xyz T1; mul R3 R3 R2', 'nrm:x H4.xyz T1; mul R3 R3 T1', 'mul R2 R2 T0; mul R2 R2 R3; mul R2 R2 T1; mul R2 R2 R3')
block('s6', 'mul R2 R2 {1.5 .5 .25 2}', 'mul R2 R2 {1.5 .5 .25 2}; mul R2 R2 {.5 .5 .75 3}', 'mul R2.xyz R2 {1.5 .5 .25 2}; mul R2.w R2 {.7}.xxxx; mul R2.xyz R2 R3; mul R2.w R2 R3', 'mul R2.xyz R2 {1.5 .5 .25 2}; mul R2.w R2 {.7}.xxxx; mul R2.xyz R2 {.5 1.5 .25 2}; mul R2.w R2 {.6}.xxxx', 'mad R2 R2 {1.5 .5 .25 2} R3; mad R2 R2 {.5 .5 .75 3} R3', 'mov R2 {1.5 .5 .25 2}; mov R3 {.5 .5 .75 3}', 'mov R4 R4; mad R2 R2 R3 R4', 'mov R4.x R4; mad R2 R2 R3 R4', 'mov R4 R4; mad R2 R2 R3 R4; mov R3 R3; mad R5 R5 R6 R3',
 'mul R5 R2 R3; add R2 R5 R2', 'mul R5 R2 R3; add R2 R5 R4', 'mul R2 R3 R5; mul R4 R2 R5', 'mad:x H4.xyz H4 H5 H6; mad:x H4.xyz H4 H5 H6', 'mad R2.x R2.x R2.y R3.x; mad R2.z R2.z R2.w R3.y', 'mad:x H4.xyz H4 H6 H7; mad:x H5.xyz H5 H6 H7', 'mad R2 R2 -|R3| R2; mad R2 R2 -R3 |R2|', 'dp4 R2.x R2 R3; dp4 R2.y R2 R3; dp4 R2.z R2 R3; dp4 R2.w R2 R3')
'''
argv = sys.argv; sys.argv = ['fpbench.py'] + argv[1:]
code = src[:cut] + more + src[cut:]
code = code.replace("print('%-24s %6.3f ms  %+7.3f +- %.3f ms  %6.1f Takte je Pixel%s'", "print('%-90s %6.3f ms  %+7.3f +- %.3f ms  %6.2f Takte je Pixel%s'").replace("print('%-24s keine Zeitstempel' % k)", "print('%-90s keine Zeitstempel' % k)").replace("print('%-8s %-20s", "print('%-8s %-90s")
exec(compile(code, 'fpbench.py', 'exec'), {'__name__': '__main__'})
