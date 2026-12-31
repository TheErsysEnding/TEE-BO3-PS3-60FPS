"""Every draw of the given drawing steps with target, size, program and textures (from a recorded picture): passlist.py record step [step ...]"""
import sys, collections; sys.path.insert(0, '@BO3@/src'); sys.stdout.reconfigure(encoding='utf8', errors='replace')
A = sys.argv[1:]; sys.argv = ['x']
from cmdscan import *
def rec(name, want):
    m = Mem(name); H = frame_start(m); R = [(s, sum(c['words'] for c in scan(m, s)[0].values())) for s in H]; start = max(R, key=lambda r: r[1])[0]; base, slot, ng = m.h[14], m.h[15], len(NAMES); st = []; G = {}; O = []; pend = []
    for a, me, V in walk(m, start):
        if isinstance(me, str): print(hex(a), me); break
        if me >= 0x20000: continue
        nonincr = me >> 16; me &= 0xffff
        if me == 0x1800:
            k = (V[0] >> 4 & 0xfffff) - base - slot * 2 * ng
            if 0 <= k < 2 * ng:
                if k & 1:
                    if st and st[-1] == k >> 1: st.pop()
                    if k == 3 or k == 1: break
                else: st.append(k >> 1)
            continue
        for i, v in enumerate(V):
            x = me if nonincr else me + 4 * i
            G[x] = v
            if x in (0x1814, 0x1824): pend.append((v >> 24) + 1)
            if x == 0x1808 and v == 0: O.append((a, tuple(st), dict(G), sum(pend))); pend = []
            if x == 0x1d94: O.append((a, tuple(st), dict(G), -1))
            if x == 0x2368 or x == 0x232c: pass
    return O
def tex(G, i):
    o = 0x1a00 + 32 * i
    if not G.get(o + 12, 0) >> 31: return None
    f = G.get(o + 4, 0); s = G.get(o + 24, 0); return '%d:%s%07x %dx%d f%02x' % (i, 'LM?S'[f & 3] if (f & 3) < 3 else '?', G.get(o, 0), s >> 16, s & 0xffff, f >> 8 & 0xff)
if __name__ == '__main__':
    O = rec(A[0], None); W = set(int(x) for x in A[1:]); last = None; n = 0
    for a, st, G, cnt in O:
        s = st[-1] if st else -1
        if s not in W: continue
        n += 1; sc = (G.get(0x8c0, 0), G.get(0x8c4, 0)); vp = (G.get(0xa00, 0), G.get(0xa04, 0)); clip = (G.get(0x200, 0), G.get(0x204, 0))
        t = [tex(G, i) for i in range(16)]; t = [x for x in t if x]
        print('%8x %2d %-14s Ziel %x fmt %x pitch %x  Flaeche %dx%d  Ausschnitt %d,%d %dx%d  Fenster %dx%d  FP %x ctl %x  mische %x %x  Maske %x Tiefe %x/%x | %s' % (a, s, 'LOESCHEN %x' % G.get(0x1d94, 0) if cnt < 0 else '%d Punkte' % cnt, G.get(0x210, 0), G.get(0x208, 0), G.get(0x20c, 0), clip[0] >> 16, clip[1] >> 16,
              sc[0] & 0xffff, sc[1] & 0xffff, sc[0] >> 16, sc[1] >> 16, vp[0] >> 16, vp[1] >> 16, G.get(0x8e4, 0), G.get(0x1d60, 0), G.get(0x310, 0), G.get(0x314, 0), G.get(0x324, 0), G.get(0xa74, 0), G.get(0xa70, 0), '  '.join(t)))
    print(n, 'Aufrufe')
