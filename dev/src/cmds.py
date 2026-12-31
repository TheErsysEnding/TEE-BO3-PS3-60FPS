"""All job modules of the game with the static record of their work command (record+20 = queue): cmds.py [part of name]"""
import sys; sys.path.insert(0, '@BO3@/src')
from strref import *
def st(a):
    try: o = a - e.ph[0][3] + e.ph[0][2]; return e.f[o:e.f.index(b'\0', o)].decode('latin1')[:50]
    except Exception: return '?'
def back(c, reg, depth=60, val=None):
    """value of a register before a call, only lis/addi/addic/ori/li chains inside the function"""
    add = 0
    for a in range(c - 4, own(c) - 4, -4):
        x = e.u(a); op, d, s, im = x >> 26, x >> 21 & 31, x >> 16 & 31, x & 0xffff; si = im - 65536 if im & 0x8000 else im
        if op in (12, 13, 14, 15) and d == reg:
            if op == 15 and s == 0: return (im << 16) + add & 0xffffffff
            if op == 14 and s == 0: return si + add & 0xffffffff
            if op == 15: return None
            add += si; reg = s
        elif op == 24 and s == reg:                       # ori rA,rS,ui
            if x >> 21 & 31 == 0 and im == 0: pass
            add += im; reg = d
        elif op == 32 and d == reg: return None
    return None
def table():
    r = []
    for c in e.calls.get(0x967dec, []):
        m, n, t = back(c, 3), back(c, 4), back(c, 5); r.append((m, st(n) if n else '?', t, [p for p in ptrs(m)] if m else []))
    return r
if __name__ == '__main__':
    for m, n, t, P in table():
        if len(sys.argv) < 2 or any(k in n for k in sys.argv[1:]): print('%-30s Modul %s Typ %s Auftrag %s' % (n, hex(m) if m else m, t, [hex(p) for p in P]))
