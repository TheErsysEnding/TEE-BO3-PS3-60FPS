"""fn.py addr [to]: disassembly of the original program with resolved constants and strings, one line per instruction group; bl targets with inclusive ms (fire/calm) where known"""
import sys, os, struct, re; sys.path.insert(0, '@BO3@/src'); sys.stdout.reconfigure(encoding='utf8', errors='replace')
A = sys.argv[1:]; sys.argv = ['x']
from elfppc import Elf
import d as dis
E = Elf('@BO3@/input/EBOOT.elf'); F = E.f
def rd(a, n):
    for p in E.ph[:3]:
        if p[3] <= a < p[3] + p[5]: o = a - p[3] + p[2]; return F[o:o + n]
    return b''
def cstr(a):
    b = rd(a, 80).split(b'\0')[0]
    return b.decode('latin1') if 3 <= len(b) < 80 and all(32 <= c < 127 or c in (10, 9) for c in b) else None
def s16(x): return x - 65536 if x & 0x8000 else x
def note(a):
    s = cstr(a)
    if s: return '"%s"' % s.replace('\n', '\\n')
    if 0xdd0000 <= a < 0xdea000:
        t = rd(a, 8)
        if len(t) == 8 and 0x10000 <= struct.unpack('>I', t[:4])[0] < 0xdd0000: return 'desc->%x' % struct.unpack('>I', t[:4])[0]
    b = rd(a, 4)
    if len(b) == 4 and 0x10000 <= a < 0xdd0000: return 'const %08x=%g' % (struct.unpack('>I', b)[0], struct.unpack('>f', b)[0])
    return ''
def show(f, e):
    H = {}; out = []
    tg = set()
    for a in range(f, e, 4):
        w = int(E.W[(a - E.B) // 4]); op = w >> 26
        if op == 16: d = w & 0xfffc; d -= (d & 0x8000) << 1; tg.add(a + d)
        if op == 18 and not w & 1: d = w & 0x3fffffc; d -= (d & 0x2000000) << 1; tg.add(a + d)
    for a in range(f, e, 4):
        w = int(E.W[(a - E.B) // 4]); op = w >> 26; rt = w >> 21 & 31; ra = w >> 16 & 31; im = s16(w & 0xffff); l = ORG(w, a); n = ''
        if a in tg: H = {}
        if op == 15 and ra == 0: H[rt] = (w & 0xffff) << 16
        elif op == 15 and ra in H: H[rt] = H[ra] + (im << 16) & 0xffffffff
        elif op in (12, 13, 14) and ra in H and (op != 14 or ra): v = H[ra] + im & 0xffffffff; n = '%x %s' % (v, note(v)); H[rt] = v
        elif op == 24 and rt in H: v = H[rt] | w & 0xffff; H[ra] = v; n = '%x %s' % (v, note(v))
        elif 32 <= op <= 55 and ra in H: v = H[ra] + im & 0xffffffff; n = '[%x] %s' % (v, note(v) if op in (48, 50) else ''); (H.pop(rt, None) if op in (32, 34, 40, 42) else None)
        elif op in (58, 62) and ra in H: n = '[%x]' % (H[ra] + s16(w & 0xfffc) & 0xffffffff)
        elif op in (18,) and w & 1: H = {k: v for k, v in H.items() if k >= 14}
        elif op in (31, 30, 21, 20) and op != 31: H.pop(ra, None)
        elif op == 31 and rt in H and (w >> 1 & 0x3ff) in (266, 40, 23, 87, 279, 10, 8, 235, 75, 21): H.pop(rt, None)
        elif op in (32, 34, 40, 42, 14, 7, 8, 12, 13): H.pop(rt, None)
        out.append('%s%x  %-34s%s' % ('>' if a in tg else ' ', a, l, ('; ' + n) if n else ''))
    return out
def ORG(w, a):
    l = dis.line(a); op = w >> 26
    if op == 18: d = w & 0x3fffffc; d -= (d & 0x2000000) << 1; return ('bl ' if w & 1 else 'b ') + '%x' % (a + d & 0xffffffff)
    return l
if __name__ == '__main__':
    f = int(A[0], 16); e = int(A[1], 16) if len(A) > 1 else E.fend(f)
    L = [x for x in show(f, e) if not re.search(r'\bnop\b', x) and not re.search(r'(std|ld|stfd|lfd) [rf]\d+,\d+\(r1\)|m[ft]lr', x)]
    w = 62
    # two columns
    for i in range(0, len(L), 2): print(''.join('%-*s' % (w, x[:110]) if j == 0 else x for j, x in enumerate(L[i:i + 2])))
