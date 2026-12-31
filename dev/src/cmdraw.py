"""Raw commands between two addresses of a recorded picture, following the jumps: cmdraw.py record from to   |   cmdraw.py record clears [step]"""
import sys; ARG = sys.argv[1:]; sys.argv = ['x']; sys.path.insert(0, '@BO3@/src')
import passlist; from passlist import *
def raw(m, start, a0, a1):
    on = 0
    for a, me, V in walk(m, start):
        if isinstance(me, str): print(hex(a), me); break
        if a == a0: on = 1
        if on: yield a, me, V
        if a == a1: break
if __name__ == '__main__':
    if ARG[1] == 'clears':
        O = rec(ARG[0], None); p = None; j = 0
        for a, st, G, cnt in O:
            if cnt < 0: print('%x Schritt %s loescht %x  Tiefe %x  Farbe %x  Ziel z %x c %x  Ausschnitt %x %x   vorher zuletzt %x' % (a, st, G.get(0x1d94, 0), G.get(0x1d8c, 0), G.get(0x1d90, 0), G.get(0x214, 0), G.get(0x210, 0), G.get(0x8c0, 0), G.get(0x8c4, 0), p or 0))
            p = a
    else:
        m = Mem(ARG[0]); H = frame_start(m); R = [(s, sum(c['words'] for c in scan(m, s)[0].values())) for s in H]; start = max(R, key=lambda r: r[1])[0]
        for a, me, V in raw(m, start, int(ARG[1], 16), int(ARG[2], 16)): print('%x  %05x  %s' % (a, me, ' '.join('%x' % v for v in V[:10]) + (' ... %d' % len(V) if len(V) > 10 else '')))
