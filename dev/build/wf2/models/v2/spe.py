"""spe.py prog cmd ...: reads the disassembly of a drawing job (build/wf2/mem/<prog>.txt; addresses = offset in the image, local store = offset + 0x4000)
  graph           functions (called by brsl or reached after bi $0) with size and callers
  fn addr [addr]  text of a function (or a range)
  tail            data behind the code: words, strings"""
import sys, re, struct
D = '@BO3@/build/wf2/mem/'
def load(p):
    I = {}
    for l in open(D + p + '.txt', encoding='utf8', errors='replace'):
        m = re.match(r'\s*([0-9a-f]+):\t((?:[0-9a-f]{2} ){4})\t(\S+)\s*(.*?)\s*(?:#\s*(.*))?$', l)
        if m: I[int(m[1], 16)] = (int(m[2].replace(' ', ''), 16), m[3], m[4].replace('\t', ' '), m[5] or '')
    return I
def funcs(I, end):
    S = {}
    for a, (w, mn, op, c) in I.items():
        if mn in ('brsl', 'brasl') and a < end:
            t = int(op.split(',')[1], 16)
            S.setdefault(t, []).append(a)
    return S
if __name__ == '__main__':
    p, c = sys.argv[1:3]; I = load(p); A = sorted(I)
    if c == 'graph':
        end = int(sys.argv[3], 16) if len(sys.argv) > 3 else max(A); S = funcs(I, end); K = sorted(S)
        for i, k in enumerate(K):
            e = K[i + 1] if i + 1 < len(K) else end
            print('%5x size %5x called %3d from %s' % (k, e - k, len(S[k]), ' '.join('%x' % x for x in S[k][:14])))
    if c == 'fn':
        a = int(sys.argv[3], 16); b = int(sys.argv[4], 16) if len(sys.argv) > 4 else None
        L = []
        while a in I and (b is None or a < b):
            w, mn, op, cm = I[a]
            if mn not in ('nop', 'lnop', 'hbrr', 'hbr', 'hbrp', 'hbra'): L.append('%5x %-7s %s' % (a, mn, op))
            a += 4
            if b is None and mn == 'bi' and op == '$0': break
        n = 4
        for i in range(0, len(L), n): print(''.join('%-46s' % x for x in L[i:i + n]).rstrip())
    if c == 'tail':
        b = open(D + p + '.bin', 'rb').read(); a = int(sys.argv[3], 16); e = int(sys.argv[4], 16) if len(sys.argv) > 4 else len(b)
        for o in range(a, e, 32): print('%5x %s  %s' % (o, ' '.join('%08x' % x for x in struct.unpack_from('>8I', b[o:o + 32].ljust(32, b'\0'))), ''.join(chr(x) if 32 <= x < 127 else '.' for x in b[o:o + 32])))
