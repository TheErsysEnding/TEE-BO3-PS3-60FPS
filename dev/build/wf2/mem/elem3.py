"""elem3.py: which sprite elements may get a box table (all materials: only effect_simple programs, blend 165 / 125, colour picture DXT1 / DXT5), how many cells and bytes that is"""
import sys, collections; sys.argv = ['x'] + (sys.argv[1:] or ['fire'])
from elem2 import *
NAME = {}
def psname(p):
    if p not in NAME: NAME[p] = S.cs(S.u32(p)) if S.ok(p) and S.ok(S.u32(p)) else '?'
    return NAME[p]
def programs(m):
    """pixel programs of every technique a material has a state entry for (as the lead's atest.py)"""
    w = [S.u32(m + 4 * i) for i in range(10)]; ent = bytes(S.rd(w[4], 40)); r = set()
    for k in range(37):
        if ent[k] == 255: continue
        t = S.u32(w[6] + 12 + 4 * k)
        if S.ok(t):
            for i in range(S.u32(t + 4) & 0xffff): r.add((k, psname(S.u32(t + 8 + 36 * i + 8)), S.u32(w[9] + 8 * ent[k]), S.u32(w[9] + 8 * ent[k] + 4)))
    return r
if __name__ == '__main__':
    M = {}; C = collections.Counter(); D = collections.Counter(); good = set(); byt = 0; pic = {}
    for x, k, e, ty, ms in el:
        a = bytes(S.rd(e + 0xbc, 12)); bl = set()
        for m in ms:
            if m not in M:
                P = programs(m); pr = {p[1].split('#')[0] for p in P}; st = {(p[2] & 0x7ff, p[2] >> 16 & 0x7ff, p[2] >> 11 & 3, p[3] & 1) for p in P}; im = [i for h, i in imgs(m) if h == 0xa0ab1041]
                fm = S.u32(im[0] + 8) >> 8 & 0xff if im else 0; wh = S.u32(im[0] + 16) if im else 0
                M[m] = (pr <= {'effect_simple.hlsl'} and bool(pr), all(s[0] in (0x165, 0x125) and s[1] == s[0] and s[2] == 1 and not s[3] for s in st), fm in (0x86, 0x88), pr, st, im[0] if im else 0, wh, fm)
        ok = all(all(M[m][:3]) for m in ms); cols, rows = a[4], a[5]
        C[('takes part' if ok else 'stays', ty)] += 1
        if ok: D[(1 << 0, a[4:9].hex())] += 1; good.add(e); [pic.setdefault(M[m][5], M[m][6:]) for m in ms]
        else:
            for m in ms:
                if not all(M[m][:3]): C['why', M[m][0], M[m][1], M[m][2], '/'.join(sorted(M[m][3]))[:60], str(sorted(M[m][4]))[:60]] += 1
    for k, v in sorted(C.items(), key=lambda x: -x[1])[:40]: print(v, k)
    print('cells bytes c0..c4 of the elements that take part:', D.most_common(24))
    s = sum((wh >> 16) * (wh & 0xffff) // (2 if f == 0x86 else 1) for wh, f in pic.values()); print('pictures', len(pic), 'top levels together', s, 'bytes; blocks', sum((wh >> 16) * (wh & 0xffff) // 16 for wh, f in pic.values())); print('largest', sorted(((wh >> 16) * (wh & 0xffff), S.cs(S.u32(i)), f) for i, (wh, f) in pic.items())[-12:])
