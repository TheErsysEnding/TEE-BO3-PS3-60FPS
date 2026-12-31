"""dead.py [prog..]: code of an SPE program that nothing can reach: from the entry 4000, from every address that stands in an 'ila' or in a data word, following all branches. Cross-check: which of it ran in the replay (lsprof)"""
import re, sys, struct, json
D = '@BO3@/build/wf1/spe_draw/'
def load(prog, img=None):
    T = {}
    for l in open(D + 'spe/%s.s' % prog):
        a, t = l.rstrip('\n').split(':', 1); T[int(a, 16)] = t.strip()[10:].strip()
    return T, open(D + (img or 'spe/%s.bin' % prog), 'rb').read()
def dead(prog, img=None):
    T, b = load(prog, img); n = len(b); W = [0x4000]; seen = set()
    # end of the code: the last function that ends with 'bi r0' before the constants
    code_end = max(a for a, t in T.items() if t.startswith('bi') and not t.startswith('bis')) + 8
    for a, t in T.items():
        m = re.match(r'ila\s+r\d+,(0x[0-9a-f]+|\d+)', t)
        if m:
            v = int(m[1], 0)
            if 0x4000 <= v < code_end and v % 4 == 0: W.append(v)
    ptr = []
    for i in range(0, n, 4):
        v = struct.unpack_from('>I', b, i)[0]
        if 0x4000 <= v < code_end and v % 4 == 0: W.append(v); ptr.append((0x4000 + i, v))
    while W:
        a = W.pop()
        while a in T and a not in seen:
            seen.add(a); t = T[a]; m = re.match(r'(br\w*|bi\w*)\s+(?:r\d+,)?(?:0x([0-9a-f]+))?', t)
            if m:
                if m[2]: W.append(int(m[2], 16))
                if m[1] in ('br', 'bi', 'bra'): break
            a += 4
    R = []; s = None
    for a in range(0x4000, code_end, 4):
        if a not in seen:
            if T.get(a, '').split()[:1] in (['nop'], ['lnop']): continue
            if s is None: s = a
            e = a
        elif s is not None: R.append((s, e + 4)); s = None
    if s is not None: R.append((s, e + 4))
    return R, code_end, n, ptr
if __name__ == '__main__':
    for p in sys.argv[1:] or ('r_draw_depth', 'r_draw_lit', 'r_draw_lit_bsp', 'r_draw_lit_static_model', 'r_shaderpatch_ps3'):
        R, e, n, ptr = dead(p); F = {int(k) for k in json.load(open(D + 't/forb.json')).get(p, [])}
        print(p, 'code to %x, image to %x' % (e, 0x4000 + n), 'dead %d bytes, pointers %d' % (sum(y - x for x, y in R), len(ptr))); print('   ', ' '.join('%x..%x(%d)%s' % (x, y, y - x, '!' if any(x <= f < y for f in F) else '') for x, y in R if y - x >= 48))
