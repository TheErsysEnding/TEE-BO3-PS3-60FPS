"""dd.py [-e elf] addr|from-to ...: compact listing of functions of the original program (or of another ELF), constants resolved, known names added"""
import sys, bisect, os, pickle; sys.path.insert(0, '@BO3@/src'); sys.stdout.reconfigure(encoding='utf8', errors='replace', newline='\n')
import capstone, re
from elfppc import Elf
_md = capstone.Cs(capstone.CS_ARCH_PPC, capstone.CS_MODE_64 | capstone.CS_MODE_BIG_ENDIAN)
BASE = '@BO3@/input/EBOOT.elf'
NAMES = {}
nf = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'names.txt')
if os.path.exists(nf):
    for l in open(nf, encoding='utf8'):
        p = l.split(None, 1)
        if len(p) == 2: NAMES[int(p[0], 16)] = p[1].strip()
def nm(a): return NAMES.get(a, '')
def vmxname(w):
    """VMX forms capstone 5 does not know (cell lvlx family)"""
    if w >> 26 != 31: return None
    xo = w >> 1 & 0x3ff; t = {519: 'lvlx', 551: 'lvrx', 647: 'stvlx', 679: 'stvrx', 775: 'lvlxl', 807: 'lvrxl', 903: 'stvlxl', 935: 'stvrxl'}.get(xo)
    return t and '%s v%d,r%d,r%d' % (t, w >> 21 & 31, w >> 16 & 31, w >> 11 & 31)
def one(a, w):
    v = vmxname(w)
    if v: return v
    for i in _md.disasm(w.to_bytes(4, 'big'), a): return (i.mnemonic + ' ' + i.op_str.replace(', ', ',')).strip()
    return '.long %08x' % w
SKIP = re.compile(r'^(nop|mflr r0|mtlr r0|std r(1[4-9]|2\d|3[01]|0|2),(0x)?[0-9a-f]+\(r1\)|ld r(1[4-9]|2\d|3[01]|0|2),(0x)?[0-9a-f]+\(r1\))$')
def lines(E, a, b, full=False):
    R = {}; out = []; targets = set()
    W = lambda x: E.W[(x - E.B) // 4]
    for x in range(a, b, 4):
        w = W(x); op = w >> 26
        if op == 16: t = x + (((w & 0xfffc) ^ 0x8000) - 0x8000); targets.add(t)
        elif op == 18 and not w & 1: targets.add(E._t(x, w))
    for x in range(a, b, 4):
        w = W(x); s = one(x, w); op = w >> 26; note = ''
        if x in targets: R.clear() if False else None
        rd, ra, rb = w >> 21 & 31, w >> 16 & 31, w >> 11 & 31; si = ((w & 0xffff) ^ 0x8000) - 0x8000; ui = w & 0xffff
        if op == 15: R[rd] = ((si << 16) if ra == 0 else (R.get(ra, None) + (si << 16) if ra in R else None)); R[rd] is None and R.pop(rd)
        elif op in (14, 12, 13):
            if ra == 0 and op == 14: R[rd] = si
            elif ra in R: R[rd] = R[ra] + si; note = '=%x' % (R[rd] & 0xffffffff) if abs(R[rd]) > 0x7fff else ''
            else: R.pop(rd, None)
        elif op == 24:
            if rd in R: R[ra] = R[rd] | ui; note = '=%x' % (R[ra] & 0xffffffff) if abs(R[ra]) > 0x7fff else ''
            else: R.pop(ra, None)
        elif op in range(32, 56) or op in (58, 62):
            if ra in R and abs(R[ra]) > 0x7fff: note = '[%x]' % ((R[ra] + (si if op < 56 else si & ~3)) & 0xffffffff)
            if op in (32, 33, 34, 35, 40, 41, 42, 43, 58): R.pop(rd, None)
        elif op == 18:
            t = E._t(x, w)
            if w & 1:
                note = nm(t); [R.pop(q, None) for q in list(range(0, 1)) + list(range(3, 13))]
        elif op == 31: R.pop(rd, None) if (w >> 1 & 0x3ff) in (266, 40, 10, 8, 104, 23, 87, 279, 21, 55, 53, 235, 75, 11, 9, 233, 73, 339, 491, 459, 489, 457, 371) else R.pop(ra, None) if (w >> 1 & 0x3ff) in (28, 60, 444, 412, 316, 124, 476, 284, 24, 536, 792, 824, 26, 58, 922, 954, 986) else None
        elif op in (20, 21, 23, 28, 29, 25, 26, 27, 30): R.pop(ra, None)
        elif op in (7, 8): R.pop(rd, None)
        if not full and SKIP.match(s): continue
        lab = '*' if x in targets else ' '
        s = s.replace('clrldi ', 'clr ').replace('0xffffffff', '')
        out.append('%s%x %s%s' % (lab, x, s, ' ' + note if note else ''))
    return out
def show(E, a, b=None, cols=4, full=False):
    b = b or E.fend(a); L = lines(E, a, b, full); print('== %x..%x %s' % (a, b, nm(a)))
    for i in range(0, len(L), cols): print(''.join('%-43s' % l for l in L[i:i + cols]).rstrip())
if __name__ == '__main__':
    A = sys.argv[1:]; elf = BASE; cols = 4; full = False
    if '-e' in A: i = A.index('-e'); elf = A[i + 1]; del A[i:i + 2]
    if '-c' in A: i = A.index('-c'); cols = int(A[i + 1]); del A[i:i + 2]
    if '-f' in A: A.remove('-f'); full = True
    E = Elf(elf)
    for q in A:
        if '-' in q: a, b = [int(x, 16) for x in q.split('-')]; show(E, a, b, cols, full)
        else: show(E, int(q, 16), None, cols, full)
