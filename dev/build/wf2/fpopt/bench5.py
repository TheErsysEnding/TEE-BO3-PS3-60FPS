"""bench5.py set[,set] [rounds] [scene]: fourth series of test programs (runner of src/fpbench.py): small blocks of instructions, each four times with a fence (FENCT) between, so the result is (cycles of one block) * 4.
bench5.py list [set ...] = print only (offline).  Sets: k1 k4 (without fences, '~' in front: result = cycles of the whole chain), k2 k3 (blocks between fences)"""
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
        o.append(ins(op.upper(), w[1], *S_, p=1 if 'x' in fl else 0, cc=1 if 'c' in fl else 0, sat=1 if 's' in fl else 0, sc=1 if '2' in fl else 0, npc=1 if 'n' in fl else 0))
    return o
import re
def block(n, *L):
    S[n] = {t: [F_] + (P(t) + [F_]) * 4 if t[0] != '#' else [F_] * 5 for t in ('#nur Zaeune',) + L}
def chain(n, *L):
    S[n] = {}
    for t in L:
        t, _, m = t.partition(' @'); one_ = P(t); k = int(m) if m else 32 // len(one_); S[n]['~' + t] = (one_ * k)
def fits():
    for n in ('k1', 'k2', 'k3', 'k4'):
        for t in list(S[n]):
            while len(prog(W(S[n][t]))) > LEN: S[n][t] = S[n][t][:-len(P(t[1:]))] if t[0] == '~' else S[n][t][:-1]
# without fences, repeated: k1
chain('k1', 'mul R2 R3 R5; mul R3 R2 R5', 'mul R2 R3 R5; mul R4 R2 R5', 'mul R5 R2 R3; add R2 R5 R2', 'mul R2 R3 R5; add R3 R2 R5', 'mul:x H4 H6 H10; mul:x H6 H4 H10', 'mul R2.xyz R2 R3; mul R2.w R2 R3', 'rcp R2.w R2.w; mul R2.xyz R2 R3; ex2 R2.w R2.w; mul R2.xyz R2 R3',
 'tex H10 T0; mul R2.xyz R2 R3; mul R2.w R2 R3', 'mul R2.w R2 R3; tex H10 T0; mul R2.xyz R2 R3; mul R2.w R2 R3', 'nrm:x H4.xyz H4; mul:x H4.xyz H4 H6; mul:x H4.w H4 H6', 'mad:x H4.xyz H4 H5 H6; mad:x H4.w H4 H5 H6', 'mad:x H4.xyz H4 H5 H6; mad:x H6.xyz H6 H7 H4', 'mad:x H4 H4 H5 H6; mad:x H7 H7 H6 H4',
 'mov R5 T0; mul R2 R2 R3', 'mov R5 T0; mul R2 R2 R5', 'mul R2 R2 {1.5 .5 .25 2}; mad R2 R2 R3 {.5 .5 .75 3} @8', 'dp3:x H4.w H4 H6; mul:x H4.xyz H4 H6', 'mad R2 R2 R3 R4; mul R2 R2 {1.5 .5 .25 2} @8')
# with fences: what may stand together in one unit (other target registers, dot products)
block('k2', 'mul R4.xyz R2 R3; mul R5.w R2 R3; mul R4.xyz R2 R3; mul R5.w R2 R3', 'mul R4.xyz R2 R3; mul R4.w R2 R3; mul R5.xyz R2 R3; mul R5.w R2 R3', 'mul:x H4.xyz H6 H8; mul:x H5.w H6 H8; mul:x H4.xyz H6 H8; mul:x H5.w H6 H8', 'mul:x H4.xyz H6 H8; mul:x H10.w H6 H8; mul:x H4.xyz H6 H8; mul:x H10.w H6 H8', 'mul R4.xyz R2 R3; mul R5.w R2 R3; mul R5.xyz R2 R3',
 'mul R4.xyz R2 R3; mul R5.xyz R2 R3; mul R4.w R2 R3', 'mul R4.xy R2 R3; mul R5.zw R2 R3; mul R4.xy R2 R3; mul R5.zw R2 R3', 'dp3 R2.x R2 R3; mul R2.w R2 R3; dp3 R2.x R2 R3; mul R2.w R2 R3', 'mul R2.w R2 R3; dp3 R2.x R2 R3; mul R2.w R2 R3; dp3 R2.x R2 R3', 'dp3 R4.w R2 R3; rcp R2.w R2.w; mul R2.xyz R2 R3', 'dp2 R2.x R2 R3; mul R2.zw R2 R3; dp2 R2.x R2 R3; mul R2.zw R2 R3',
 'mul R2.w R2 R3; mul R2.xyz R2 R3; mul R2.w R2 R3; mul R2.xyz R2 R3', 'mul R2.w R2 R3; nrm:x H8.xyz H4; mul R2.xyz R2 R3', 'nrm:x H4.xyz H4; mul:x H4.xyz H4 H6; mul:x H4.w H4 H6', 'rcp R2.w R2.w; tex H10 T0; mul R2.xyz R2 R3; mul R2.w R2 R3', 'mul R2.zw R2 R3; tex H10 T0; mul R2.xy R2 R3; mul R2.zw R2 R3', 'mul R2.w R2 T0; tex H10 T0; mul R2.xyz R2 R3', 'min R2.xyz R2 R3; slt R2.w R2 R3; max R2.xyz R2 R3; frc R2.w R2')
# inputs, numbers, other instructions
block('k3', 'mov R5 T0; mul R2 R2 R3', 'mov R5 T0; mul R2 R2 R5', 'mov R5 T0; mad R2 R2 R3 R5', 'mul R2.xyz R2 T0; mul R2.w R2 R3', 'mul R2.xyz R2 T0; mul R2.w R2 T0', 'mul R2.xyz R2 T0; mul R2.w R2 R3; mul R2.w R2 R3', 'mov R5.xyz T0; mul R2.w R2 R3; mul R2.xyz R2 R3; mul R2.w R2 R3', 'dp3 R2.w T0 R2; mul R2.xyz R2 R3', 'add R2 R2 T0; mul R2 R2 R3', 'mul R2.x R2 T0; mul R2 R2 R3',
 'mul R2.xyz R2 {1.5 .5 .25 2}; mul R2.w R2 R3; mul R2.xyz R2 R3; mul R2.w R2 {.7}.xxxx', 'mul R2.xyz R2 {1.5 .5 .25 2}; mul R2.w R2 {1.5 .5 .25 2}; mul R2.xyz R2 R3', 'mad R2.xyz R2 {1.5 .5 .25 2} R3; rcp R2.w R2.w; mad R2.xyz R2 {.5 .5 .25 2} R3; ex2 R2.w R2.w', 'txl H10 T0 {0}.xxxx; mul R2 R2 R3', 'mov:c H15 {1}.xxxx; mul R2 R2 R3; mul R2 R2 R3', 'mul R2 R2 R3; fencb R0; mul R2 R2 R3', 'mov R5 T0; tex H10 T1; mul R2 R2 R3', 'tex H10 T0; mov R5 R5')
# registers that wait: the third register of a sum
chain('k4', 'mad R2 R2 R3 R4; tex H10 T0', 'mad R2 R2 R3 R4; mul R2 R2 R3', 'mad R2 R2 R3 R4; mul R5 R5 {1.5 .5 .25 2} @8', 'mul R5 R2 R3; add R5 R5 R4; mul R2 R5 R6', 'mov R4 R4; mad R2 R2 R3 R4', 'mul R2 R2 R3; mad R2 R2 R3 R4; mul R2 R2 R4', 'mad:x H4.xyz H4 H6 H8; mad:x H4.w H4 H6 H8; tex H10 T0', 'mul R2 R2 R3; mul R4 R4 R5; mul R6 R6 R3',
 'mul R2.xyz R2 R3; mul R4.w R4 R3; mul R2.xyz R2 R4', 'mad:x H4.xyz H4 H5 H6; nrm:x H8.xyz H4; mul:x H5.xyz H8 H4', 'mov R5 T0; mov R6 T1', 'mov R5.xyz T0; mov R6.w T0; mul R2 R2 R3', 'tex H10 T0; mad:x H4.xyz H10 H11 H4; mul:x H4.w H10 H11', 'dp3:x H4.x H4 H5; dp3:x H4.y H4 H6; dp3:x H4.z H4 H7')
fits()
'''
argv = sys.argv; sys.argv = ['fpbench.py'] + argv[1:]
code = src[:cut] + more + src[cut:]
code = code.replace("print('%-24s %6.3f ms  %+7.3f +- %.3f ms  %6.1f Takte je Pixel%s'", "print('%-90s %6.3f ms  %+7.3f +- %.3f ms  %6.2f Takte je Pixel%s'").replace("print('%-24s keine Zeitstempel' % k)", "print('%-90s keine Zeitstempel' % k)").replace("print('%-8s %-20s", "print('%-8s %-90s")
exec(compile(code, 'fpbench.py', 'exec'), {'__name__': '__main__'})
