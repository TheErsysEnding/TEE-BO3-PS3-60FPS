"""fakebw.py: stand-in for abw/ldfile/crowd so that pb.py can be tried out on the PC (PBFAKE=1): the stub runs in ppcrun, the time stamps come from a simple made-up model of the chip"""
import sys, struct, re; sys.path[:0] = ['@BO3@/src/ppc', '@BO3@/build/wf2/post', '@BO3@/src']
import ppcrun, pbsets, random; from ir import load as irload, O, COMP, DOT, TEXS
T = '/fake/'; M = ppcrun.Machine(ppcrun.BASE, snap='@BO3@/logs/snap/r20c'); M.map(0xc31c0000, 0x40000); [M.write(a, pbsets.orig(a, pbsets.LEN[a])) for a in pbsets.LEN]; M.hook(0x3db9a8, ret=0); BASE, REP = 7808, 0x39d00000; now = [0]; N = [0]
class F:
    def quit(s): print('fake: closed;', N[0], 'measurements; originals back:', all(M.read(a, pbsets.LEN[a]) == pbsets.orig(a, pbsets.LEN[a]) for a in pbsets.LEN), 'sites back:', [hex(M.r32(x)) for x in (0x3d5218, 0x3d5f68)])
def ftp(): return F()
def total(): return 0x1000
def get(f, p): return b''
def cyc(a):
    """made-up model: two neighbours share a cycle when they read at most two full registers together"""
    P = irload(M.read(a, pbsets.LEN[a])); R = [frozenset(r >> 1 if h else r for t, r, h, *_ in i.src if t == 0) for i in P]; c = k = 0
    while k < len(P):
        if k + 1 < len(P) and len(R[k] | R[k + 1]) <= 2 and not (P[k].op in TEXS and P[k + 1].op in TEXS) and P[k + 1].op not in TEXS: k += 2
        else: k += 1
        c += 1
    return c
import os
if os.environ.get('PBMODEL'):                    # the model of the passes instead of the made-up one (how fast does a search get there?)
    import cyc as _cy; _c0 = cyc
    def cyc(a):
        if a == pbsets.FZ: return 7
        from fx import words; b = M.read(a, pbsets.LEN[a]); return _cy.cost(_cy.dec(b[:words(b)[1]], (1,) if a == pbsets.CC else ()))
def send(f, c, secs=0, idle=0, first=0):
    o = ''
    for x in c.split('; '):
        w = x.split()
        if w[0] == 'gpu' and w[1] == '1': o += 'base %d reports %x\n' % (BASE, REP)
        elif w[0] == 'mcall': r = M.call(int(w[1], 16), int(w[2], 16)); assert r.stop == 'ret', r; now[0] += 1; N[0] += 1; C = {a: cyc(a) * .0576 + random.gauss(0, .002) for a in pbsets.LEN}; f.C = C
        elif w[0] == 'mark': o += 'mark %s n=%d t=%d\n' % (w[1], now[0], now[0])
        elif w[0] == 'r32':
            a, n = int(w[1], 16), int(w[2]) if len(w) > 2 else 1; v = []
            if REP <= a < REP + 0x40000:
                i = (a - REP) >> 4; P = BASE - 64
                if P <= i < P + 34: k = i - P; t = 1000000 * (k // 2 + 1) * 3; t += int(1e6 * f.C[pbsets.CC] if k == 25 else 1e6 * f.C[pbsets.FX] if k == 31 else 30000 if k & 1 else 0); v = [t if k // 2 not in (13, 14) else 0]
                else: k = (i - BASE) % 96 // 2; s = 5000000; e = s + int(1e6 * (f.C[pbsets.FZ] if k == 23 else 3.2)); v = [0, s, 0, 0, 0, e]
            else: v = M.r32(a, n) if n > 1 else [M.r32(a)]
            o += '%08x: %s\n' % (a, ' '.join('%08x' % q for q in v[:n]))
        elif w[0] == 'w32' and M.mapped(int(w[1], 16)): pass
    return o
def load(f, B, secs=40):
    for a, b in B:
        if not M.mapped(a, len(b)): M.map(a & ~4095, (len(b) + 8191) & ~4095)
        M.write(a, b)
    return 'ok'
