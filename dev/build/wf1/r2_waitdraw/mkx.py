"""cross reference of data addresses in our build (constant tracking inside each function) as sorted numpy arrays: t/x_v.npy (address), t/x_a.npy (code address | kind in the low 2 bits: 0 = address built, 1 = load, 2 = store)"""
import pickle, struct, numpy as np, sys
O = '@BO3@/build/wf1/r2_waitdraw/t/'
B, END, starts, T, calls = pickle.load(open(O + 'meta_new.pkl', 'rb'))
E = open('@BO3@/build/patch/zm_t35s.elf', 'rb').read(0xdba620)
W = np.frombuffer(E, '>u4').astype(np.int64); base = 0x10000
ST = set(starts); V = []; A = []
LOAD = {32, 33, 34, 35, 40, 41, 42, 43, 48, 49, 50, 51}; STORE = {36, 37, 38, 39, 44, 45, 52, 53, 54, 55}
KEEP = {0, 32, 4, 68, 467, 151, 149, 183, 181, 215, 247, 407, 439, 150, 214, 86, 278, 246, 1014, 982, 598, 854, 231, 135, 167, 199, 487, 663, 727, 695, 759, 983}
LOG = {24, 26, 27, 28, 58, 60, 124, 284, 316, 412, 444, 476, 536, 539, 792, 794, 824, 826, 827, 922, 954, 986, 413}
R = {}
def add(v, k, a):
    if 0xdd0000 <= v < 0x2ca0000: V.append(v); A.append(a | k)
i0 = (B - base) // 4; L = W.tolist()
for i in range(i0, len(L)):
    a = base + 4 * i; w = L[i]
    if a in ST: R = {}
    op = w >> 26; d = w >> 21 & 31; ra = w >> 16 & 31; im = w & 0xffff; si = im - 65536 if im & 0x8000 else im
    if op == 15:
        if ra == 0: R[d] = im << 16
        elif ra in R: R[d] = (R[ra] + (si << 16)) & 0xffffffff
        else: R.pop(d, None)
    elif op in (12, 13, 14):
        if op == 14 and ra == 0: R.pop(d, None)
        elif ra in R: v = (R[ra] + si) & 0xffffffff; R[d] = v; add(v, 0, a)
        else: R.pop(d, None)
    elif op == 24:
        if d in R:
            v = R[d] | im; R[ra] = v
            if im: add(v, 0, a)
        else: R.pop(ra, None)
    elif op in LOAD or op in STORE or op in (58, 62):
        if op in (58, 62): si &= ~3
        k = 1 if op in LOAD or op == 58 else 2
        if ra in R: add((R[ra] + si) & 0xffffffff, k, a)
        if op in (33, 35, 41, 43, 49, 51, 37, 39, 45, 53, 55) or op in (58, 62) and w & 3 == 1: R.pop(ra, None)
        if k == 1 and (op < 48 or op == 58): R.pop(d, None)
    elif op == 31:
        xo = w >> 1 & 0x3ff
        if xo == 444 and (w >> 11 & 31) == d and d in R: R[ra] = R[d]
        elif xo in KEEP: pass
        elif xo in LOG: R.pop(ra, None)
        else: R.pop(d, None)
    elif op in (20, 21, 23, 25, 26, 27, 28, 29, 30): R.pop(ra, None)
    elif op in (7, 8): R.pop(d, None)
    elif op == 18 and w & 1 or op == 19 and w & 1 and (w >> 1 & 0x3ff) in (16, 528):
        for k in (0, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12): R.pop(k, None)
V = np.array(V, np.uint32); A = np.array(A, np.uint32); o = np.argsort(V, kind='stable'); np.save(O + 'x_v.npy', V[o]); np.save(O + 'x_a.npy', A[o]); print(len(V))
