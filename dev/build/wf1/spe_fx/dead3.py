"""dead3.py progs..: code that nobody can reach: roots = 4000, every constant (ila) and every data word that is an address inside of the code; ranges of bytes"""
import re, sys, struct
def go(p):
    L = {}
    for l in open('@BO3@/build/wf1/spe_fx/spe/%s.s' % p):
        a, t = l.rstrip('\n').split(': ', 1); L[int(a, 16)] = t.split(' #')[0]
    b = open('@BO3@/build/wf1/spe_fx/spe/%s.bin' % p, 'rb').read(); end = 0x4000 + len(b); seen = set(); W = [0x4000]
    def walk():
        while W:
            a = W.pop()
            while a in L and a not in seen:
                seen.add(a); t = L[a]
                m = re.match(r'(br\w*|brsl)\s+(?:\$\d+,)?0x([0-9a-f]+)$', t)
                if m:
                    W.append(int(m[2], 16))
                    if m[1] == 'br': break
                m = re.match(r'ila\s+\$\d+,(\d+)$', t)
                if m and 0x4000 <= int(m[1]) < end and int(m[1]) % 4 == 0: W.append(int(m[1]))
                if re.match(r'bi\s', t) or t.startswith('stop'): break
                a += 4
    walk()
    # data words that look like addresses of the code
    last = max(seen); 
    for k in range(3):
        for i in range(0, len(b), 4):
            v = struct.unpack_from('>I', b, i)[0]
            if 0x4000 <= v < end and v % 4 == 0 and (0x4000 + i) not in seen: W.append(v)
        walk()
    used = set(a & ~15 for a in seen)
    # constants read with lqr / lqa or by address
    for a in list(seen):
        m = re.match(r'(lqr|stqr|lqa|stqa)\s+\$\d+,0x([0-9a-f]+)$', L[a])
        if m: used.add(int(m[2], 16) & ~15)
        m = re.match(r'(ila|il)\s+\$\d+,(\d+)$', L[a])
        if m: used.add(int(m[2]) & ~15)
    R = []; s = None
    for a in range(0x4000, end + 16, 16):
        if a < end and a not in used and not any((a + q) in seen for q in (0, 4, 8, 12)):
            if s is None: s = a
        elif s is not None:
            if a - s >= 48: R.append((s, a))
            s = None
    print(p, 'end %x' % end); print('   ', ' '.join('%x..%x(%d%s)' % (x, y, y - x, '' if any(b[x - 0x4000:y - 0x4000]) else ' zero') for x, y in R))
for p in sys.argv[1:]: go(p)
