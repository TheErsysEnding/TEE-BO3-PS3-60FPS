"""sl.py prog from to [cols]: SPE listing out of spe_<prog>.txt, several per line, hints and nops left out"""
import sys, re, os
H = os.path.dirname(os.path.abspath(__file__)) + '/'
def load(n):
    T = {}
    for l in open(H + 'spe_%s.txt' % n):
        m = re.match(r'\s*([0-9a-f]+): ((?:[0-9a-f]{2} ){4}) *(\S+)\s*([^#]*)(?:# (\S+))?', l)
        if m: T[int(m[1], 16)] = (m[3], m[4].strip().replace('$', 'r'), m[5])
    return T
def show(T, a, b, n=5, w=33):
    L = []
    tg = {int(x[1].split(',')[-1], 16) for y, x in T.items() if x[0] in ('br', 'brz', 'brnz', 'brhz', 'brhnz', 'brsl') and '0x' in x[1]}
    for x in range(a, b, 4):
        if x in T and T[x][0] not in ('lnop', 'nop', 'hbrr', 'hbra', 'hbr', 'hbrp'): L.append('%s%x %s %s' % ('*' if x in tg else '', x, T[x][0], T[x][1]))
    for i in range(0, len(L), n): print(''.join(('%-' + str(w) + 's') % x for x in L[i:i + n]).rstrip())
if __name__ == '__main__':
    T = load(sys.argv[1])
    if sys.argv[2] == 'calls':
        for t in sys.argv[3:]: print(t, ['%x %s' % (a, x[0]) for a, x in sorted(T.items()) if x[1].endswith('0x' + t) and not x[0].startswith('hbr')])
    else: show(T, int(sys.argv[2], 16), int(sys.argv[3], 16), int(sys.argv[4]) if len(sys.argv) > 4 else 5)
