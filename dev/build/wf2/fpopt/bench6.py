"""bench6.py set[,set] [rounds] [scene]: fifth series of test programs (runner of src/fpbench.py): small blocks of instructions, each four times with a fence (FENCT) between, so the result is (cycles of one block) * 4.
bench6.py list [set ...] = print only (offline).  Sets: m1 (whole chains, '|' = FENCT, '!' = FENCB, '@n' = n times), m2 (blocks between fences)"""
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
    for n in ('m1', 'm2'):
        for t in list(S[n]):
            assert len(prog(W(S[n][t]))) <= LEN, (t, len(prog(W(S[n][t]))))
# m1: is a result of the first unit free for the second one only when a fence opens the pass?  '~' = chain; '|' = FENCT, '!' = FENCB at this place
def seq(n, *L):
    for t in L:
        head, _, body = t.partition(' :: ') if ' :: ' in t else ('', '', t); body, _, m = body.partition(' @'); o = []
        for part in head.split('&') if head else []: o += [F_] if part.strip() == '|' else P(part)
        for r in range(int(m)):
            for w in body.split('&'):
                w = w.strip()
                if w == '|': o.append(F_)
                elif w == '!': o.append(ins('FENCB', 'R0', no=1))
                elif w == '|2': o += [F_] if r % 2 == 0 else []
                elif w == '|3': o += [F_] if r % 3 == 0 else []
                else: o += P(w)
        S[n]['~' + t] = o
S['m1'] = {}; S['m2'] = {}
X_ = 'mul R2 R3 R5; mul R4 R2 R5'; Y_ = 'mul R5 R2 R3; add R2 R5 R2'; Z_ = 'mul R2 R3 R5; mul R3 R2 R5'; V_ = 'mov R5 T0; mad R2 R2 R3 R5'; U_ = 'tex H10 T0; mad:x H4 H4 H6 H10'
seq('m1', X_ + ' @12', '| & ' + X_ + ' @12', '|2 & ' + X_ + ' @12', '|3 & ' + X_ + ' @12', '| :: ' + X_ + ' @12', 'mul R6 R6 R6 :: ' + X_ + ' @12', 'mul R2 R3 R5 & ! & mul R4 R2 R5 @12',
 Y_ + ' @12', '| & ' + Y_ + ' @12', '| :: ' + Y_ + ' @12', '| & ' + Z_ + ' @12', V_ + ' @12', '| & ' + V_ + ' @12', U_ + ' @12', '| & ' + U_ + ' @12', '| & mul R2 R2 R3; mul R2 R2 R3 @12', 'mul R2 R2 R3 & | & mul R2 R2 R3 @12')
# m2: how many registers may one pass write; sums of three registers behind a fence
block('m2', 'mul R4.xyz R2 R3; mul R5.w R2 R3; mul R6.xyz R2 R3; mul R6.w R2 R3', 'mul R4.xyz R2 R3; mul R4.w R2 R3; mul R5.xyz R2 R3; mul R6.w R2 R3', 'tex H10 T0; mul R4.xyz R2 R3; mul R6.w R2 R3', 'tex H10 T0; mul R4.xyz R2 R3; mul R4.w R2 R3', 'mul:x H4.xyz H6 H8; mul:x H5.w H6 H8; mul:x H10.xyz H6 H8; mul:x H11.w H6 H8',
 'mul:x H4.xyz H6 H8; mul:x H10.w H6 H8; mul:x H12.xyz H6 H8', 'mov R5.xyz T0; mov R6.w T0; mul R2 R2 R3', 'mov R5.xyz T0; mov R5.w T0; mul R2 R2 R3', 'mov R5.xyz T0; mov R5.w T0; mul R2.xyz R2 R3; mul R2.w R2 R3', 'mad R2 R2 R3 R5; mul R6 R6 {1.5 .5 .25 2}', 'mul R6 R2 R3; mad R2 R6 R5 R4',
 'mul R6.w R2 R3; mul R6.xyz R2 R3; mul R4.xyz R6 R3; mul R4.w R6 R3', 'mul R4.xyz R2 R3; rcp R4.w R2.w; mad R5.xyz R4 R2 R3; mul R5.w R4 R2', 'nrm:x H4.xyz H4; dp3:x H10.x H4 H6; mul:x H10.w H4 H6', 'max R5.xyz T0 {.1 .2 .3 .4}; mul R2 R2 R3')
fits()
'''
argv = sys.argv; sys.argv = ['fpbench.py'] + argv[1:]
code = src[:cut] + more + src[cut:]
code = code.replace("print('%-24s %6.3f ms  %+7.3f +- %.3f ms  %6.1f Takte je Pixel%s'", "print('%-90s %6.3f ms  %+7.3f +- %.3f ms  %6.2f Takte je Pixel%s'").replace("print('%-24s keine Zeitstempel' % k)", "print('%-90s keine Zeitstempel' % k)").replace("print('%-8s %-20s", "print('%-8s %-90s")
exec(compile(code, 'fpbench.py', 'exec'), {'__name__': '__main__'})
