"""bench8.py set[,set] [rounds] [scene]: fifth series of test programs (runner of src/fpbench.py): small blocks of instructions, each four times with a fence (FENCT) between, so the result is (cycles of one block) * 4.
bench8.py list [set ...] = print only (offline).  Sets: p1 (two operations in one unit with different registers, components, modifiers), p2 (the same with inputs and numbers)"""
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
    for n in ('p1', 'p2'):
        for t in list(S[n]):
            assert len(prog(W(S[n][t]))) <= LEN, (t, len(prog(W(S[n][t]))))
# p1: two operations in one unit that read DIFFERENT registers, other components, other modifiers
Q4 = lambda a, b, c, d: '; '.join((a, b, c, d))
block('p1', 'mul R4 R2 R2; mul R5 R3 R3',
 'mul R4.xyz R2 R2; mul R4.w R3 R3; mul R5.xyz R2 R3; mul R5.w R2 R3', 'mul R4.xyz R2 R2; mul R4.w R3 R3; mul R5.xyz R2 R2; mul R5.w R3 R3',
 'mul R2.xyz R2 R3; mul R2.w R2.x R3.x; mul R2.xyz R2 R3; mul R2.w R2.x R3.x', 'mul R2.xyz R2 R3; mul R2.w R2.y R3.z; mul R2.xyz R2 R3; mul R2.w R2.z R3.y', 'mul R2.xyz R2.wzyx R3; mul R2.w R2 R3; mul R2.xyz R2 R3.wwww; mul R2.w R2 R3',
 'mul:x H4.xyz H4 H5; mul:x H4.w H6 H7; mul:x H5.xyz H4 H7; mul:x H5.w H6 H5', 'mul:x H4.xyz H4 H5; mul:x H4.w H6.x H7.y; mul:x H5.xyz H4.x H7; mul:x H5.w H6.z H5.y',
 'mul:x H4.xyz H4 H6; mul R3.w R3 R2; mul:x H4.xyz H4 H6; mul R3.w R3 R2', 'mul:s R2.xyz R2 R3; mul R2.w R2 R3; mul:s R2.xyz R2 R3; mul R2.w R2 R3', 'mul:2 R2.xyz R2 R3; mul R2.w R2 R3; mul:2 R2.xyz R2 R3; mul R2.w R2 R3', 'mul:x2 H4.xyz H4 H6; mul:x H4.w H4 H6; mul:x2 H4.xyz H4 H6; mul:x H4.w H4 H6',
 'mul R2.xy R2 R3; mul R2.zw R2.xyxy R3.xyxy; mul R2.xy R2.zwzw R3.zwzw; mul R2.zw R2 R3', 'mad R2.xyz R2 R3 R3; mad R2.w R3 R2 R2; mad R2.xyz R2 R3 R3; mad R2.w R3 R2 R2', 'mad R2.xyz R2 R3 R2.w; mad R2.w R3.x R2.y R2.z; mad R2.xyz R2 R3 R2.w; mad R2.w R3.x R2.y R2.z',
 'mul R2.xyz R2 R3; add R2.w R2.x R3.y; max R2.xyz R2 R3; mad R2.w R2.y R3.x R2.z', 'ex2 R4.w R2.x; mul R2.xyz R2 R3', 'rcp R4.w R2.x; mul R2.xyz R2 R3; mul R2.xyz R2 R3')
# p2: the same with inputs and numbers; one number with two components read by one sum
block('p2', 'mul R4.xyz R2 T0.y; mul R4.w R2.x R3.y', 'mad R4.xyz R2 T0 R3; mul R4.w R2 R3', 'mad R4.xyz R2.x T0 R3; mul R5.w R2.y R3.z', 'mov R5 T0.xxxx; mul R2 R2 R3', 'mov R5.xyz T0; mul R2.w R3.x R2.y; mul R2.xyz R2 R3; mul R2.w R2.x R3.z',
 'mad R2 R2 {1.5 .5 .25 2}.xxxx {1.5 .5 .25 2}.yyyy; mul R2 R2 R3', 'mad R2.xyz R2 {1.5 .5 .25 2}.xxxx {1.5 .5 .25 2}.yyyy; mul R2.w R2 R3; mul R2.xyz R2 R3; mul R2.w R2 R3', 'mul R2.xyz R2 {1.5 .5 .25 2}.xxxx; mul R2.w R2 R3; mul R2.xyz R2 R3; mul R2.w R2.x {1.5 .5 .25 2}.xxxx',
 'mul:x H4.xyz H4 {1.5 .5 .25 2}.xxxx; mul:x H4.w H6.x H4.y; mad:x H5.xyz H4 H6 H7; mul:x H5.w H6 H5', 'nrm:x H4.xyz T1; mul:x H5.xyz H5 H6; mul:x H5.w H5.x H6.y', 'tex H10 T0; mul:x H4.xyz H4 H6; mul:x H4.w H4.x H6.y', 'tex H10 T0; mul:x H10.xyz H10 H10; mul:x H4.w H4.x H4.y', 'mul:x H4.w H4.x H6.y; tex H10 T0; mul:x H4.xyz H4 H6; mul:x H4.w H4.x H6.y',
 'dp3:x H4.w H4 H6; mul:x H5.w H4.x H6.y; mul:x H4.xyz H4 H6; mul:x H6.w H4.x H6.y', 'div:x H5.xyz H4 H6.w; mul:x H5.w H4.x H6.y; mul:x H4.xyz H4 H6', 'sgt R4.w T0.x R2.x; mul R2 R2 R3')
fits()
'''
argv = sys.argv; sys.argv = ['fpbench.py'] + argv[1:]
code = src[:cut] + more + src[cut:]
code = code.replace("print('%-24s %6.3f ms  %+7.3f +- %.3f ms  %6.1f Takte je Pixel%s'", "print('%-90s %6.3f ms  %+7.3f +- %.3f ms  %6.2f Takte je Pixel%s'").replace("print('%-24s keine Zeitstempel' % k)", "print('%-90s keine Zeitstempel' % k)").replace("print('%-8s %-20s", "print('%-8s %-90s")
exec(compile(code, 'fpbench.py', 'exec'), {'__name__': '__main__'})
