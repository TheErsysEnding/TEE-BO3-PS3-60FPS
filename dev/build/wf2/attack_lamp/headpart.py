"""headpart.py: what the main thread writes into a lamp list in front of the part of the job (list + 128 up to the start)"""
from pr import *
def walk(s, a, stop, lim=40000):
    out = []
    while lim:
        lim -= 1
        if a == stop: return out, a
        w = r32(s, a, 1)[0]
        if w & 0xe0000003 == 0x20000000: out.append((a, 'jump', [0x30000000 + (w & 0x1ffffffc)])); a = 0x30000000 + (w & 0x1ffffffc); continue
        if w & 3 == 2: out.append((a, 'call', [0x30000000 + (w & 0x1ffffffc)])); a += 4; continue
        if w == 0: a += 4; continue
        n = w >> 18 & 0x7ff; out.append((a, '%x' % (w & 0xfffc), list(r32(s, a + 4, n)) if n else [])); a += 4 + 4 * n
    return out, a
if __name__ == '__main__':
    for s, L, h, st in (("r20", 25, 0x384de500, 0x384de510), ("r20", 28, 0x384ea500, 0x384ea510)):
        o, e = walk(s, h + 128, st); print(s, L, len(o), 'commands, end %x' % e, 'head', ' '.join('%08x' % x for x in r32(s, h, 8)))
        import collections; C = collections.OrderedDict()
        for a, m, v in o: k = m if m != '1efc' else '1efc c%d' % v[0]; C.setdefault(k, []).append((a, v))
        for k, x in C.items(): print('   %-10s %3d  %s' % (k, len(x), ' | '.join('%x: %s' % (a, ' '.join('%x' % y for y in v[:6])) for a, v in x[:3])))
