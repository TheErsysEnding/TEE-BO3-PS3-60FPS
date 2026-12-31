"""s.py prog from [to] : SPE disassembly, several per line; without 'to' until the function's end (bi $0 followed by a new prologue)"""
import sys, re
P = sys.argv[1]; L = {}
for l in open('@BO3@/build/wf1/r2_waitdraw/spe/%s.s' % P):
    a, t = l.rstrip('\n').split(': ', 1); L[int(a, 16)] = t.split(' #')[0].replace('$', 'r')
a = int(sys.argv[2], 16); b = int(sys.argv[3], 16) if len(sys.argv) > 3 else a + 0x400
tg = set()
for x, t in L.items():
    m = re.match(r'(br\S*|bi\S*) .*?0x([0-9a-f]+)$', t)
    if m and not t.startswith('brsl'): tg.add(int(m[2], 16))
o = []; W = 6
def flush():
    global o
    if o: print('%x: ' % o[0][0] + ' | '.join(t for x, t in o)); o = []
for x in range(a, b, 4):
    t = L.get(x, '?')
    if x in tg: flush(); print('L%x:' % x)
    if t in ('lnop', 'nop') or t.startswith('hb'): continue
    o.append((x, t))
    if t.startswith(('br', 'bi')) or sum(len(q[1]) + 3 for q in o) > 200: flush()
flush()
