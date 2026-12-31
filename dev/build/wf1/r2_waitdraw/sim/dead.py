"""code of an SPE program that nothing can reach (from the entry and from every address in the static data)"""
import re, sys, struct
def dead(prog, extra=(), cut=()):
    T = {}; 
    for l in open('@BO3@/build/wf1/r2_waitdraw/spe/%s.s' % prog):
        a, t = l.rstrip('\n').split(': ', 1); T[int(a, 16)] = t
    b = open('@BO3@/build/wf1/r2_waitdraw/spe/%s.bin' % prog, 'rb').read(); end = max(T) + 4; W = [0x4000] + list(extra); seen = set()
    for i in range(0, len(b), 4):
        v = struct.unpack_from('>I', b, i)[0]
        if 0x4000 <= v < end and v % 4 == 0 and 0x4000 + i not in range(0x4000, 0x4000) : W.append(v) if i >= 0 and T.get(0x4000 + i, '').startswith(('?', '.')) or i + 0x4000 >= end else None
    for a, t in T.items():
        m = re.match(r'ila\s+\S+?,(\d+)', t)
        if m and 0x4000 <= int(m[1]) < end and int(m[1]) % 8 == 0: W.append(int(m[1]))
    while W:
        a = W.pop()
        while a in T and a not in seen:
            if any(x <= a < y for x, y in cut): break
            seen.add(a); t = T[a]; m = re.match(r'(br\w*|bi\w*)\s+(?:\$\d+,)?(?:0x([0-9a-f]+))?', t)
            if m:
                if m[2]: W.append(int(m[2], 16))
                if m[1] in ('br', 'bi', 'bra'): break
            a += 4
    R = []; s = None
    for a in range(0x4000, end, 4):
        if a in T and a not in seen and T[a].split()[0] not in ('nop', 'lnop'):
            if s is None: s = a
            e = a
        elif a in seen:
            if s is not None: R.append((s, e + 4)); s = None
    if s is not None: R.append((s, e + 4))
    return R, end, len(b)
if __name__ == '__main__':
    for p in sys.argv[1:]:
        R, e, n = dead(p); print(p, 'code to %x, image to %x' % (e, 0x4000 + n), 'dead %d bytes' % sum(y - x for x, y in R), ' '.join('%x..%x' % r for r in R if r[1] - r[0] >= 32))
