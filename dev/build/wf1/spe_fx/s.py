"""s.py prog from [to]: SPE disassembly of one program, several per line (after r2_waitdraw/s.py)"""
import sys, re
P = sys.argv[1]; L = {}
for l in open('@BO3@/build/wf1/spe_fx/spe/%s.s' % P):
    a, t = l.rstrip('\n').split(': ', 1); L[int(a, 16)] = t.split(' #')[0].replace('$', 'r')
tg = {}
for x, t in L.items():
    m = re.match(r'(br\S*|bi\S*) .*?0x([0-9a-f]+)$', t)
    if m and not t.startswith('brsl'): tg.setdefault(int(m[2], 16), []).append(x)
W = 220
def dump(a, b, W=W):
    o = []
    def flush():
        nonlocal o
        if o: print('%x: ' % o[0][0] + ' | '.join(t for x, t in o)); o = []
    for x in range(a, b, 4):
        t = L.get(x, '?')
        if x in tg: flush(); print('L%x:' % x + '   <- ' + ' '.join('%x' % q for q in tg[x][:6]))
        if t in ('lnop', 'nop') or t.startswith('hb'): continue
        o.append((x, t))
        if t.startswith(('br', 'bi')) or sum(len(q[1]) + 3 for q in o) > W: flush()
    flush()
if __name__ == '__main__':
    a = int(sys.argv[2], 16); b = int(sys.argv[3], 16) if len(sys.argv) > 3 else a + 0x400; dump(a, b)
