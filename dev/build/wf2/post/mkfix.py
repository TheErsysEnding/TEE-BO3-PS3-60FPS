"""mkfix.py [fz name] [cc name] [fx name]: writes part/fixp.S (part/fixp.in + table + our programs) and part/part_fixp.json from the chosen forms of pbsets.py (or res/search.pkl with "best")"""
import sys, struct, json, os, re; sys.path[:0] = ['@BO3@/build/wf2/post', '@BO3@/src']; ARG = sys.argv[1:]; sys.argv = ['x']
from fx import *; import pbsets, pm; from pbsets import FX, CC, FZ
CN = 0xc31dcd00; P = '@BO3@/build/wf2/post/part/'; m = pm.M('frame1', None); M64 = (1 << 64) - 1
def total(b):
    h = 0
    for x in struct.unpack('>%dQ' % (len(b) // 8), b): h = (h ^ x) * 0x10001b3 & M64
    return h
# without glow: the same new form as the colour correction, one factor instead of two
CNT = 'TEX H0.xyz, f[TEX0] tex0\nMUL.X H0.xyz, H0, {-5.19921875}.x\nEX2.X H1.x, H0.x\nEX2.X H1.y, H0.y\nEX2.X H1.z, H0.z\nADD_sat.X H0.xyz, -H1, {1}.x\nDIVSQ.X H0.x, |H0.x|, H0.x\nDIVSQ.X H0.y, |H0.y|, H0.y\nDIVSQ.X H0.z, |H0.z|, H0.z\nMAD.X H0.xyz, H0, {0.96875, 0.015625}.x, {0.96875, 0.015625}.y\nTEX H0, H0 tex1'
def make(fz, cc, cn, fx, rg=(5, 3, 3, 8)):
    from ir import load, regs
    R = [('fz', 0x1987148, FZ, 320, 0x30643ac0, fz), ('cc', 0x198723c, CC, 448, 0x30642630, cc), ('cn', 0x1987244, CN, 352, 0x30642940, cn), ('fx', 0x1987140, FX, 880, 0x3062e300, fx)]
    T = []; D = []; at = 32 * len(R); sv = 64; num = None
    for (n, mat, chip, ln, hd, prog), r in zip(R, rg):
        o = m.rd(chip, ln); b = asm(prog) if isinstance(prog, str) else prog; h0 = struct.unpack('>I', m.rd(hd, 4))[0]; k = regs(load(b)); k = max(k, r); h1 = h0 & 0xffff00ff | k << 8
        if h1 == h0: h1 = h0 & 0xffff00ff | (k + 1) << 8                         # the head must show that our program is there
        assert words(b)[1] == len(b) <= ln and words(o)[1] == ln, n; T.append('    .long 0x%x, 0x%08x, 0x%08x, %d, 0x%08x, 0x%08x, %d, 0x%08x        # %s: %d instructions instead of %d' % (mat, h0, h1, ln // 8, total(o) >> 32, total(o) & 0xffffffff, at, sv << 16 | len(b) // 4, n, len(words(b)[0]), len(words(o)[0]))); at += len(b); sv += ln
        D.append('# %s\n' % n + '\n'.join('#   ' + x for x in text(b)) + '\n' + '\n'.join('    .long ' + ', '.join('0x%08x' % x for x in struct.unpack_from('>%dI' % min(8, (len(b) - q) // 4), b, q)) for q in range(0, len(b), 32)))
        if n == 'fx':
            q = 0; num = []
            for w, kk in words(b)[0]:
                q += 16
                if kk:
                    v = [struct.unpack('>f', struct.pack('>I', SW(x)))[0] for x in struct.unpack('>4I', kk)]
                    if abs(v[0] - pbsets.A_) < 1e-9: num.append((1, q))
                    if abs(v[0] - pbsets.C_) < 1e-9: num.append((2, q))
                    q += 16
    open(P + 'fixp.S', 'w', newline='\n').write(open(P + 'fixp.in').read() + '\n'.join(T + D) + '\n'); d = {'FIXW': 'work+0', 'TEST': 1}
    if num: num = dict(num); assert set(num) == {1, 2}; d.update(FXN1=num[1], FXN2=num[2])
    J = {'at': 'd39000', 'work': '2c9d200', 'parts': {'fixp': {'files': ['build/wf2/post/part/fixp.S'], 'defs': d, 'zero': sv, 'places': [['3cdcf4', '4800dcb5', 'bl fix_fz'], ['3d5904', '480060a5', 'bl fix_cc'], ['3d5a50', '48005f59', 'bl fix_cn'], ['3d5ccc', '48005cdd', 'bl fix_fx']]}}, 'variants': {'0': [], '1': ['fixp']}}
    open(P + 'part_fixp.json', 'w', newline='\n').write(json.dumps(J, indent=1) + '\n'); print('numbers of the picture size at', num, 'work memory', sv)
if __name__ == '__main__':
    import forms13
    F = pbsets.FXS(); C = pbsets.CCS(); Z = pbsets.FZS(); g = lambda D, k: D[[x for x in D if x.startswith(k)][0]]
    make(g(Z, ARG[0] if ARG else 'FZ4 new'), g(C, ARG[1] if len(ARG) > 1 else 'CC8 new'), forms13.CN8 if len(ARG) < 4 else CNT, g(F, ARG[2] if len(ARG) > 2 else 'FX13 new'))
