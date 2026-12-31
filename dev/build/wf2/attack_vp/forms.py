"""instruction forms: which combinations does a set of programs use that another one does not? forms.py NEW KNOWN [KNOWN ...] (files like v19.bin)"""
import struct, sys, collections
D = '@BO3@/build/wf2/attack_vp/'
def rd(p):
    b = open(D + p, 'rb').read(); n, = struct.unpack_from('<I', b); k = 4; R = {}
    for i in range(n): a, nw = struct.unpack_from('<2I', b, k); R[a] = struct.unpack_from('<%dI' % nw, b, k + 8); k += 8 + 4 * nw
    return R
VN = 'NOP MOV MUL ADD MAD DP3 DPH DP4 DST MIN MAX SLT SGE ARL FRC FLR SEQ SFL SGT SLE SNE STR SSG ARR ARA TXL'.split(); SN = 'NOP MOV RCP RCC RSQ EXP LOG LIT BRA BRI CAL CLI RET LG2 EX2 SIN COS BRB CLB PSH POP'.split()
VS = {1: 1, 2: 3, 3: 5, 4: 7, 5: 3, 6: 3, 7: 3, 8: 3, 9: 3, 10: 3, 11: 3, 12: 3, 13: 1, 14: 1, 15: 1, 16: 3, 17: 0, 18: 3, 19: 3, 20: 3, 21: 0, 22: 1, 23: 1, 24: 1, 25: 1}
def ins(w):
    i = 3; I = []
    while w[i] & 0x3ffff == 0xb80: k = w[i] >> 18; I += [w[i + 1 + j:i + 5 + j] for j in range(0, k, 4)]; i += 1 + k
    return I
def reach(I):
    """instructions that can be executed"""
    S = set(); L = [0]
    while L:
        p = L.pop()
        while p < len(I) and p not in S:
            S.add(p); q = I[p]; so = q[1] >> 27
            if so in (8, 9, 17): L.append((q[2] & 63) << 3 | q[3] >> 29)
            if so == 9 and (q[0] >> 10 & 7) == 7: break
            if q[3] & 1: break
            p += 1
    return S
def form(q):
    d0, d1, d2, d3 = q; vo, so = d1 >> 22 & 31, d1 >> 27; sr = [(d1 & 0xff) << 9 | d2 >> 23, d2 >> 6 & 0x1ffff, (d2 & 63) << 11 | d3 >> 21]; use = VS.get(vo, 0) | (4 if so and so not in (9, 17, 8) else 0)
    ty = lambda k: '-' if not use >> k & 1 else {0: '0', 1: 'r', 2: 'v', 3: 'c'}[sr[k] & 3]
    vr, sre, out, vm, sm = d0 >> 15 & 63, d3 >> 7 & 63, d3 >> 2 & 31, d3 >> 13 & 15, d3 >> 17 & 15
    v = VN[vo] + ('.reg' if vo and vr != 63 else '') + ('.out' if vo and d0 >> 30 & 1 and out != 31 else ''); s = SN[so] + ('.reg' if so and sre != 63 and so not in (9, 17) else '') + ('.out' if so and not d0 >> 30 & 1 and out != 31 else '')
    fl = [n for n, b in (('sat', d0 >> 26 & 1), ('cc', d0 >> 14 & 1), ('cc29', d0 >> 29 & 1), ('test', d0 >> 13 & 1), ('idx-in', d0 >> 27 & 1), ('rel', d3 >> 1 & 1)) if b]
    same = 'same reg' if vo and so and vr == sre != 63 and so not in (9, 17) else ''; shared = 'src2 shared' if vo in (3, 4) and so and so not in (9, 17) else ''
    return (v + ' ; ' + s, ''.join(ty(k) for k in range(3)), ' '.join(fl), same, shared, bool(d3 & 1))
def census(f, only=None):
    C = collections.Counter(); ex = {}
    for a, w in rd(f).items():
        I = ins(w); R = reach(I)
        for p in R: k = form(I[p]); C[k] += 1; ex.setdefault(k, '%x:%d' % (a, p))
    return C, ex
if __name__ == '__main__':
    N, ex = census(sys.argv[1]); K = collections.Counter()
    for f in sys.argv[2:]: K += census(f)[0]
    for lv, name in ((lambda k: k[0], 'operation pair with its destinations'), (lambda k: k[:1] + k[2:5], 'and flags, same register, shared source'), (lambda k: k[:5], 'and kinds of the sources (r = register, v = attribute, c = constant)')):
        a = collections.Counter(); b = {lv(k) for k in K}
        for k, n in N.items(): a[lv(k)] += n
        only = {k: n for k, n in a.items() if k not in b}; print('%s: %d forms, %d not in the known ones' % (name, len(a), len(only)))
        for k, n in sorted(only.items(), key=lambda x: -x[1])[:30]: print('   %5d x %s   e.g. %s' % (n, k, next(v for q, v in ex.items() if lv(q) == k)))
