"""tex.py record : textures per drawing step, only units the pixel program really reads. Units, formats, sizes, mip levels, place, filter, anisotropy; draws and indices"""
import sys, collections, struct; A = sys.argv[1:]; sys.path.insert(0, '@BO3@/build/wf2/mem')
from frame import *
FM = {0x81: 'B8', 0x82: '1555', 0x83: '4444', 0x84: '565', 0x85: '8888', 0x86: 'DXT1', 0x87: 'DXT3', 0x88: 'DXT5', 0x8b: 'G8B8', 0x8d: 'X8L8', 0x8f: '655', 0x90: 'Z24S8', 0x91: 'Z24S8F', 0x92: 'Z16', 0x93: 'Z16F', 0x94: 'X16', 0x95: 'Y16X16', 0x97: '5551', 0x9a: 'F16x4', 0x9b: 'F32x4', 0x9c: 'F32', 0x9d: 'D1555', 0x9e: 'D888', 0x9f: 'F16x2'}
FI = {1: 'NEAR', 2: 'LIN', 3: 'N_MN', 4: 'L_MN', 5: 'N_ML', 6: 'TRI', 7: 'CONV'}
def units(b):
    """texture units read by a pixel program: Counter unit -> reads"""
    o = 0; U = collections.Counter(); n = 0; tx = {23, 24, 25, 47, 49, 51, 52, 53}
    N1 = {}
    while o + 16 <= len(b):
        w = [x >> 16 | (x & 0xffff) << 16 for x in struct.unpack_from('>4I', b, o)]; d = w[0]; op = d >> 24 & 63; br = w[2] >> 31; o += 16; n += 1
        if any(v & 3 == 2 for v in w[1:]) and not br: o += 16
        elif br and w[1] & 3 == 2: o += 16
        if op in tx and not br: U[d >> 17 & 15] += 1
        if d & 1: break
    return U, n
_c = {}
def fpunits(m, a):
    if a not in _c:
        base = m.h[5] if a & 3 == 1 else m.h[4]; b = None
        for k in (0x3000, 0x1800, 0x800, 0x300):
            b = m.b(base + (a & ~3), k)
            if b: break
        _c[a] = units(b) if b else (None, 0)
    return _c[a]
def desc(R, i):
    o = (0x1a00 + 32 * i) >> 2; off, f, ad, c0, c1, fl, rc = (int(R[o + k]) for k in range(7)); c3 = int(R[(0x1840 + 4 * i) >> 2]); fo = f >> 8 & 255; dim = f >> 4 & 15; mip = f >> 16 & 15
    w, h = rc >> 16, rc & 0xffff; dep = c3 >> 20
    b = fo & ~0x60; an = c0 >> 4 & 7; mn = fl >> 16 & 7; mg = fl >> 24 & 7; bias = fl & 0x1fff; bias = (bias - 0x2000 if bias & 0x1000 else bias) / 256
    return dict(en=c0 >> 31, off=off, loc='ram' if f & 3 == 2 else 'vram', cube=f >> 2 & 1, dim=dim, fmt=FM.get(b, '%02x' % b), lin=fo >> 5 & 1, un=fo >> 6 & 1, mip=mip, w=w, h=h, d=dep, pitch=c3 & 0xfffff, aniso=[1, 2, 4, 6, 8, 10, 12, 16][an], min=FI.get(mn, mn), mag=FI.get(mg, mg), bias=bias, minl=(c0 >> 19 & 0xfff) / 256, maxl=(c0 >> 7 & 0xfff) / 256, ak=c0 >> 2 & 1, wrap='%06x' % (ad & 0xffffff), zf=ad >> 28 & 15, gam=ad >> 20 & 15, us=ad >> 24 & 15, c1=c1)
if __name__ == '__main__':
    z, R = load(A[0]); m = Mem(A[0]); st = z['step']; kind = z['kind']; idx = z['idx']; T = collections.defaultdict(collections.Counter); ND = collections.Counter(); NI = collections.Counter(); X = collections.defaultdict(set)
    for n in range(len(st)):
        if kind[n] == 9 or kind[n] == 0: continue
        r = R[n]; U, ni = fpunits(m, int(r[0x8e4 >> 2])); ND[st[n]] += 1; NI[st[n]] += idx[n]
        if U is None: T[st[n]]['program missing'] += 1; continue
        for u, k in U.items():
            q = desc(r, u); s = '%-6s %s%s%s %s%s %4dx%-4d%s mip%-2d %s%s an%d wrap%s zf%x us%x gam%x %s%s%s' % (q['fmt'], 'CUBE ' if q['cube'] else '3D ' if q['dim'] == 3 else '', 'lin ' if q['lin'] else 'swz ', 'UN ' if q['un'] else '', q['loc'], '' if q['en'] else ' DISABLED', q['w'], q['h'], 'x%d' % q['d'] if q['dim'] == 3 else '', q['mip'], q['min'], '' if q['mag'] == 'LIN' else '/mag ' + str(q['mag']), q['aniso'], q['wrap'], q['zf'], q['us'], q['gam'], 'bias%g ' % q['bias'] if q['bias'] else '', 'minl%g ' % q['minl'] if q['minl'] else '', 'maxl%g' % q['maxl'] if q['maxl'] != 12 else '')
            T[st[n]][s] += 1; X[st[n], s].add(q['off'])
    for s in sorted(T):
        print('== step %d %s: %d draws, %d indices' % (s, NAMES[s] if s < len(NAMES) else '-', ND[s], NI[s]))
        for k, v in T[s].most_common(int(A[1]) if len(A) > 1 else 40): print('   %5d draws %4d textures  %s' % (v, len(X[s, k]), k))
