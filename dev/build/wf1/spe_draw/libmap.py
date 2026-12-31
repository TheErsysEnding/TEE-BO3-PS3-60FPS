"""libmap.py: the same library functions in the four drawing programs (same instructions apart from relative addresses)"""
from dead2 import *
import json
PS = ('r_draw_lit', 'r_draw_depth', 'r_draw_lit_bsp', 'r_draw_lit_static_model')
LF = {'waittag': 0x20ca0, 'put4': 0x20cd8, 'put8': 0x20d78, 'get1': 0x20e18, 'get2_dead': 0x20ea0, 'get4x_dead': 0x20f40, 'get4': 0x20fd8, 'get8': 0x21070, 'getring_dead': 0x21108, 'geta': 0x212a8, 'puta': 0x21460, 'getring': 0x215f8, 'getw': 0x21798, 'putw': 0x21968, 'putd1': 0x21b08, 'putd2': 0x21c98, 'at_21e38': 0x21e38, 'at_21ed8': 0x21ed8, 'at_22030': 0x22030, 'at_220f0': 0x220f0, 'at_22238': 0x22238, 'at_22470': 0x22470, 'var_22708': 0x22708,
      'a22750': 0x22750, 'a22810': 0x22810, 'a228d0': 0x228d0, 'a229a0': 0x229a0, 'a22a60': 0x22a60, 'a22b20': 0x22b20, 'a22be0': 0x22be0, 'a22c98': 0x22c98, 'q22f88': 0x22f88, 'q23400': 0x23400, 'd239fc': 0x239fc, 'p23a48': 0x23a48, 'v205a0': 0x205a0, 'g20640': 0x20640, 'g20908': 0x20908, 'g19af0': 0x19af0, 'll_f540': 0xf540, 'at_1f4b0': 0x1f4b0, 'memset': 0xe550, 'relcond_21e38': 0x21e38}
def norm(t):
    t = re.sub(r'0x[0-9a-f]{4,5}\b', 'X', t); return re.sub(r'^(ila\s+r\d+),\d{5,6}$', r'\1,X', t)
def find(T, U, a, n=22):
    pat = [norm(T[a + 4 * i]) for i in range(n)]; first = pat[0]
    return [b for b in U if norm(U[b]) == first and all(b + 4 * i in U and norm(U[b + 4 * i]) == pat[i] for i in range(n))]
if __name__ == '__main__':
    TT = {p: load(p)[0] for p in PS}; R = {p: {} for p in PS}
    for n, a in LF.items():
        out = []
        for p in PS:
            f = find(TT['r_draw_lit'], TT[p], a) or find(TT['r_draw_lit'], TT[p], a, 10); R[p][n] = f; out.append(','.join('%x' % x for x in f[:3]) or '-')
        print('%-14s %s' % (n, '  '.join('%-14s' % x for x in out)))
    json.dump(R, open(D + 't/libmap.json', 'w'))
