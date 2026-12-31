"""bench9.py set[,set] [rounds] [scene]: a piece of a real pixel program cut off after 1, 2, 3 ... instructions: every step of the time shows where a new pass begins (runner of src/fpbench.py).
Sets: q1 .. q6 (pieces of 1460, 930, 1477), r1 (small chains).  bench9.py list [set ...] = print only (offline)"""
import sys
src = open('@BO3@/src/fpbench.py', encoding='utf8').read()
cut = src.index('def variants(names):')
more = r'''
import pickle
C_ = {}
for tag in 'ab': C_.update(pickle.load(open('@BO3@/build/wf2/fpopt/chunks_%s.pkl' % tag, 'rb')))
for n_, key in (('q1', '1460 old part 1'), ('q2', '930 old part 4'), ('q3', '1477 old part 6'), ('q4', '1460 old part 2'), ('q5', '1477 new part 5'), ('q6', '930 old part 2')):
    L_ = [([*w], K) for w, K in next(v for k, v in C_.items() if k.startswith(key))]; F0 = L_[0]; L_ = L_[1:-1]
    S[n_] = {'%s first %02d' % (key, m): [F0] + L_[:m] + [F0] for m in range(1, len(L_) + 1)}
    for k in S[n_]: assert len(prog(W(S[n_][k]))) <= LEN, k
F_ = ins('FENCT', 'R0', no=1)
def P(t):
    o = []
    for q in t.split(';'):
        w = re.findall(r'\{[^}]*\}(?:\.\w+)?|[^\s{}]+', q); op, _, fl = w[0].partition(':'); S_ = []
        for s in w[2:]:
            if s[0] == '{': n, _, sw = s[1:].partition('}'); S_.append((sw or '.xyzw', tuple(float(v) for v in n.split())))
            elif s[0] == 'T' or s[:2] == '-T': S_.append(s.replace('T', 'TEX', 1))
            else: S_.append(s)
        o.append(ins(op.upper(), w[1], *S_, p=1 if 'x' in fl else 0, sat=1 if 's' in fl else 0, sc=1 if '2' in fl else 0))
    return o
import re
S['r1'] = {}
for t in ('mul R2 R3 R5; mul R3 R2 R5', 'mul R2 R4 R6; mul R4 R2 R6', 'mul R2 R3 R4; mul R3 R2 R4', 'mul R2 R3 R5; mul R3 R2 R2', 'mul R3 R2 R5; add R2 R3 R2', 'mul:x H4 H6 H10; mul:x H6 H4 H6', 'mov R2 R3; mul R3 R2 R5', 'mul R2 R3 R5; mov R3 R2'):
    S['r1']['~' + t] = P(t) * 12; S['r1']['~| :: ' + t] = [F_] + P(t) * 12; S['r1']['~mul R6 :: ' + t] = P('mul R6 R6 R6') + P(t) * 12
for t in ('mad R2 R2 R3 R4', 'mul R2 R2 R3; mul R4 R4 R5', 'mul R2 R2 R3; mul R4 R4 R3', 'mul:x H4.xyz H4 H6; mul:x H5.xyz H5 H8', 'mul:x H4.xyz H4 H6; mul:x H8.xyz H8 H10', 'mul:x H4.x H4 H6; mul:x H8.x H8 H10', 'mul:x H4.w H4 H6; mul:x H4.xyz H4 H8', 'mul:x H4.w H4 H6; mul:x H4.xyz H4 H8; mul:x H10.xyz H10 H12', 'mul R2.w R2 R3; mul R2.xyz R2 R4', 'mul R2.w R2 R3; mul R2.xyz R2 R4; mul R5 R5 R6'):
    S['r1']['~| :: ' + t] = [F_] + P(t) * (24 // len(P(t))); S['r1']['~| & ' + t] = ([F_] + P(t)) * 8
for k in S['r1']: assert len(prog(W(S['r1'][k]))) <= LEN, k
'''
argv = sys.argv; sys.argv = ['fpbench.py'] + argv[1:]
code = src[:cut] + more + src[cut:]
code = code.replace("print('%-24s %6.3f ms  %+7.3f +- %.3f ms  %6.1f Takte je Pixel%s'", "print('%-90s %6.3f ms  %+7.3f +- %.3f ms  %6.2f Takte je Pixel%s'").replace("print('%-24s keine Zeitstempel' % k)", "print('%-90s keine Zeitstempel' % k)").replace("print('%-8s %-20s", "print('%-8s %-90s")
exec(compile(code, 'fpbench.py', 'exec'), {'__name__': '__main__'})
