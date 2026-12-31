"""cmds.py: every transfer command of the figures program (channel 21): which command, who calls the function, is it covered by the memory of lines (writes and atomics must drop lines)"""
import json, bisect, collections, re
from sl import load
T = load('entity_offload_spu'); W = {int(a, 16) for a in json.load(open('cache2/words.json'))}
tg = lambda a: int(T[a][1].split(',')[-1], 16) if '0x' in T[a][1] else None
FN = sorted({tg(a) for a in T if T[a][0] == 'brsl' and tg(a)} | {0x4000}); fn = lambda a: FN[bisect.bisect_right(FN, a) - 1]; end = lambda f: (FN + [0x40000])[bisect.bisect_right(FN, f)]
callers = collections.defaultdict(list)
for a in T:
    if T[a][0] in ('brsl', 'br', 'brz', 'brnz', 'brhz', 'brhnz') and tg(a) and (T[a][0] == 'brsl' or fn(tg(a)) != fn(a)): callers[tg(a) if T[a][0] == 'brsl' else fn(tg(a))].append(a)
NAME = {0x20: 'PUT', 0x21: 'PUTB', 0x22: 'PUTF', 0x40: 'GET', 0x41: 'GETB', 0x42: 'GETF', 0x24: 'PUTL', 0x44: 'GETL', 0xd0: 'GETLLAR', 0xb4: 'PUTLLC', 0xb0: 'PUTLLUC', 0xb8: 'PUTQLLUC', 0x30: 'PUTR'}
def val(a, reg, n=60):
    for b in range(a - 4, a - 4 * n, -4):
        if b not in T: return None
        o, r = T[b][0], [x.strip() for x in T[b][1].split(',')]
        if r and r[0] == reg and o not in ('stqd', 'stqa', 'stqx', 'stqr', 'wrch', 'brz', 'brnz', 'brhz', 'brhnz', 'hbr'):
            if o == 'il' or o == 'ila': return int(r[1], 0)
            return '%s %s @%x' % (o, T[b][1], b)
    return None
for a in sorted(T):
    if T[a][0] == 'wrch' and 'ch21' in T[a][1]:
        r = T[a][1].split(',')[1].strip(); v = val(a, r); f = fn(a); hk = ['%x' % w for w in sorted(W) if f <= w < end(f)]
        k = [('%x' % fn(c)) + ('*' if c in W else '') for c in callers[f]]
        print('%6x in %6x  cmd %-22s hooks inside: %-26s callers (function, * = the call itself is changed): %d %s' % (a, f, NAME.get(v, v), ' '.join(hk[:3]), len(k), ' '.join(sorted(set(k)))[:110]))
