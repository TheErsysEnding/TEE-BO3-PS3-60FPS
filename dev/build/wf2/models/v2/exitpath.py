"""exitpath.py: which code and which fixed places of the local store does the job r_draw_lit still use after the call at fe08 (its last one: 'list finished')?"""
import re, sys
I = {}
for l in open('@BO3@/build/spe/r_draw_lit.txt', encoding='utf8', errors='replace'):
    m = re.match(r'\s*([0-9a-f]+):\t((?:[0-9a-f]{2} ){4})\t(\S+)\s*(.*?)\s*(?:#\s*(.*))?$', l)
    if m: I[int(m[1], 16)] = (int(m[2].replace(' ', ''), 16), m[3], m[4].replace('\t', ' '))
W = [0xfe0c, 0x1b4b0] + [a + 4 for a, (w, mn, op) in I.items() if mn == 'brsl' and op.endswith('0xfc80')]
# return points further out: behind every call of the functions that contain those calls, up to the start code
def fn_of(a):                                     # start of the function around a: target of a brsl at or before a
    return max(t for t in T if t <= a)
T = sorted({int(op.split(',')[1], 16) for a, (w, mn, op) in I.items() if mn in ('brsl', 'brasl')} | {0x1258, 0x1c468, 0})
C = {}
for a, (w, mn, op) in I.items():
    if mn in ('brsl', 'br', 'brz', 'brnz', 'brhz', 'brhnz') and ',' in op or mn == 'br':
        t = int(op.split(',')[-1], 16); C.setdefault(t, []).append((a, mn))
seen = set(); todo = [0xfc80]; ret = set()
while todo:
    f = todo.pop()
    for a, mn in C.get(f, []):
        if mn == 'brsl': ret.add(a + 4)
        g = fn_of(a)
        if g not in seen and a < 0x1f000: seen.add(g); todo.append(g)
print('functions that lead to the main part:', [hex(x) for x in sorted(seen)]); print('return points:', [hex(x) for x in sorted(ret)])
V = set(); Q = list(ret) + W; ind = []; ls = {}
while Q:
    a = Q.pop()
    while a in I and a not in V:
        V.add(a); w, mn, op = I[a]
        if mn in ('lqr', 'stqr'): ls.setdefault(int(op.split(',')[1], 16) + 0x4000, set()).add((a, mn))
        if mn in ('lqa', 'stqa', 'ila'):
            v = int(op.split(',')[1], 0)
            ls.setdefault(v, set()).add((a, mn))
        if mn == 'brsl': Q.append(int(op.split(',')[1], 16)); a += 4; continue
        if mn == 'br': a = int(op, 16); continue
        if mn in ('brz', 'brnz', 'brhz', 'brhnz'): Q.append(int(op.split(',')[1], 16)); a += 4; continue
        if mn == 'bisl' or mn.startswith('bi') and mn not in ('bi',): ind.append((hex(a), mn, op)); a += 4; continue
        if mn == 'bi': 
            if op != '$0': ind.append((hex(a), mn, op))
            break
        if mn == 'stop': break
        a += 4
R = []
for a in sorted(V):
    if R and a - R[-1][1] <= 64: R[-1][1] = a
    else: R.append([a, a])
print(len(V), 'instructions, local store:', ' '.join('%x..%x' % (a + 0x4000, b + 0x4003) for a, b in R)); print('indirect:', ind)
print('fixed places:', ' '.join('%x(%s)' % (k, ','.join(sorted({'%x:%s' % x for x in v}))[:60]) for k, v in sorted(ls.items())))
