"""surf.py rec: finds the XSurface record of every figure draw of a recorded picture and compares its fields with the state of the draw"""
import sys, collections, numpy as np
sys.path.insert(0,'@BO3@/build/wf2/attack_order_b/chain'); from hid import *
def main_words(m):
    for r in m.R:
        if r[0] == 0x30000000: return np.frombuffer(r[2], '>u4', r[1]//4, r[3])
TB = {}
def texbones(m, D_):
    """matrices (n x 3 x 4 floats) of the draws whose bones lie in a vertex texture (more than 122 bones): address from the chip commands in front of the draw"""
    want = {d.addr: d for d in D_}; best = None; tex = None
    for h in sm.frame_start(m):
        n = sum(1 for x in sm.walk(m, h))
        if best is None or n > best[0]: best = (n, h)
    for a, me, V in sm.walk(m, best[1]):
        if isinstance(me, str): break
        if me == 0x20001: continue
        x = me & 0xffff
        if x <= 0x900 < x + 4 * len(V): tex = V[(0x900 - x) // 4:]
        if a in want or a - 4 in want:
            d = want.get(a) or want.get(a - 4)
            if (d.step, d.no) not in TB: n = 160; f = tex[1] & 3 if len(tex) > 1 else 1; TB[(d.step, d.no)] = np.frombuffer(bytes(m.arr((0xc0000000 if f == 1 else 0x30000000) + tex[0], 48 * n, 'u1')), '>u4').reshape(n, 3, 4)
def world2(d,U):
    """world positions of figure corners: blend of the bones, then the matrix c376..c379 of the draw (the bones are relative to the origin of the bone job, c379 = that origin - eye)"""
    if (d.step, d.no) in TB:
        c = np.frombuffer(d.C.astype('>u4').tobytes(), '>f4').astype(np.float32).reshape(512, 4); M_ = np.frombuffer(TB[(d.step, d.no)].tobytes(), '>f4').astype(np.float32).reshape(-1, 3, 4)
        p = sm.attr(d, 0, U)[:, :3] * c[392, 3] + c[392, :3]; w = sm.attr(d, 14, U); b = sm.attr(d, 15, U).astype(np.int64); r = np.zeros((len(U), 3, 4), np.float32)
        for k in range(4): r += w[:, k][:, None, None] * M_[b[:, k]]
        W = np.stack([(r[:, q, :3] * p).sum(1) + r[:, q, 3] for q in range(3)], 1)
    else: W=sm.world(d,U)
    if W is None or not sm.skinned(d): return W
    c=np.frombuffer(d.C.astype('>u4').tobytes(),'>f4').astype(np.float32).reshape(512,4); return W[:,0:1]*c[376,:3]+W[:,1:2]*c[377,:3]+W[:,2:3]*c[378,:3]+c[379,:3]
def surfaces(m, lo=0x30000000, hi=0x39f00000):
    """all records of the 0x3... memory that look like an XSurface: list of (address, 28 words, buffers 20 words)"""
    W = main_words(m); N = len(W); out = []; Q = []; A = W[(lo-0x30000000)//4:(hi-0x30000000)//4]
    for c in range(0, len(A), 1 << 22):                       # word +48 of a record that starts at a multiple of 16
        p = A[c+12:c+(1<<22)+12:4].astype(np.uint32); k = np.nonzero((p >= 0x30000000) & (p < 0x39f00000) & ((p & 15) == 0))[0]; k = k[k < (1 << 20)]
        w6 = A[np.minimum(c + 4*k + 6, len(A)-1)].astype(np.uint32); k = k[((w6 >> 16) != 0) & ((w6 & 0xffff) != 0)]; b = (A[c + 4*k + 12].astype(np.int64) - 0x30000000)//4; good = b + 20 < N; k = k[good]; b = b[good]
        cnt = W[b+1].astype(np.int64); sz = W[b+2].astype(np.int64); base = A[c + 4*k + 7].astype(np.int64)
        k = k[(W[b].astype(np.int64) <= 16) & (cnt != 0) & (cnt <= 65535) & (sz >= 8*cnt) & (sz <= 16*cnt + 4096) & (base + (A[c + 4*k + 6].astype(np.int64) >> 16) <= cnt)]; Q += [lo + 4*(c + 4*int(x)) for x in k]
    for s in Q:
        b = (int(W[(s-0x30000000)//4 + 12])-0x30000000)//4; out.append((s, W[(s-0x30000000)//4:(s-0x30000000)//4+28], W[b:b+20]))
    return out
def drawkey(d): return (d.G.get(0x1680), d.G.get(0x16b8), d.G.get(0x181c))
def reckey(w, b):
    fl = int(w[5]); idx = (int(w[10])-0x30000000) if fl & 0x400 else (int(b[16])&0x7fffffff)+int(w[10])
    return (int(b[13])+int(w[8]), int(b[15])+8*int(w[17]) & 0xffffffff, idx)
def match(m, L):
    R = {}
    for s, w, b in surfaces(m): R.setdefault(reckey(w, b), (s, w, b))
    return R
if __name__ == '__main__':
    rec = sys.argv[1]; m, L, eye = table(rec, '../sim/stat.json' if rec == 'frame2' else '../sim/stat3.json'); R = match(m, L); print('records', len(R))
    for st in (8, 9, 14, 15, 20, 31):
        S = [d for d in L if d.step == st and d.k == 'SKIN']; hit = [d for d in S if drawkey(d) in R]
        print('step', st, 'draws', len(S), 'found', len(hit), 'local vertices', sum(not d.G[0x1680]>>31 for d in S), 'local index', sum(d.G[0x1820]==0x10 for d in S), 'local weights', sum(not d.G[0x16b8]>>31 for d in S))
        for d in S:
            if drawkey(d) in R:
                s, w, b = R[drawkey(d)]; d.surf = R[drawkey(d)]
                nt = sum(c for f, c in d.R)//3; assert nt == int(w[6]) & 0xffff, (hex(s), nt, hex(w[6])); assert (f32(np.array(w[:4], np.uint32)) == f32(d.C[392])).all()
        X = {int(R[drawkey(d)][0]): R[drawkey(d)][1] for d in hit}
        print('   surfaces', len(X), 'largest vertices', max([int(w[6])>>16 for w in X.values()] or [0]), 'largest triangles', max([int(w[6])&0xffff for w in X.values()] or [0]), 'flags', collections.Counter(hex(w[5]) for w in X.values()).most_common(8))
        miss = [d for d in S if drawkey(d) not in R][:5]
        for d in miss: print('   not found', d.no, [hex(x) for x in drawkey(d)], 'tri', sum(c for f, c in d.R)//3)
