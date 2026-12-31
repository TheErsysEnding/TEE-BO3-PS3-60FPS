"""tx.py: textures of a recorded picture. tex(m, regs, unit) -> dictionary + level 0 as array h x w x 4 (R G B A, 0..255) for the formats DXT1/3/5, A8R8G8B8, B8 (2D)"""
import sys, numpy as np; sys.path[:0] = ['@BO3@/build/wf2/mem', '@BO3@/src']
def info(r, u):
    b = (0x1a00 + 32 * u) >> 2; of, f, ad, c0, c1, fl, rc, bc = (int(x) for x in r[b:b + 8]); c3 = int(r[(0x1840 >> 2) + u])
    return dict(on=c0 >> 31, off=of, loc=f & 3, fmt=f >> 8 & 0x9f, ln=f >> 13 & 1, un=f >> 14 & 1, cube=f >> 2 & 1, dim=f >> 4 & 15, mips=f >> 16, w=rc >> 16, h=rc & 0xffff, d=c3 >> 20, pitch=c3 & 0xfffff, wrap=(ad & 15, ad >> 8 & 15, ad >> 16 & 15), gamma=ad >> 20 & 15, c1=c1, filt=fl, c0=c0, addr=ad)
def exp5(x): return x << 3 | x >> 2
def dxt(b, w, h, fmt, pitch=0):
    bw, bh = (w + 3) // 4, (h + 3) // 4; bs = 8 if fmt == 0x86 else 16; pitch = pitch or bw * bs; a = np.frombuffer(b, np.uint8, pitch * bh).reshape(bh, pitch)[:, :bw * bs].reshape(bh, bw, bs)
    cb = a if bs == 8 else a[..., 8:]; c0 = cb[..., 0].astype(np.int32) | cb[..., 1].astype(np.int32) << 8; c1 = cb[..., 2].astype(np.int32) | cb[..., 3].astype(np.int32) << 8; bits = cb[..., 4].astype(np.uint32) | cb[..., 5].astype(np.uint32) << 8 | cb[..., 6].astype(np.uint32) << 16 | cb[..., 7].astype(np.uint32) << 24
    rgb = lambda c: np.stack([exp5(c >> 11), (c >> 5 & 63) << 2 | (c >> 5 & 63) >> 4, exp5(c & 31)], -1); p0, p1 = rgb(c0), rgb(c1); four = ((c0 > c1) | (bs == 16))[..., None]; P = np.stack([p0, p1, np.where(four, (2 * p0 + p1) // 3, (p0 + p1) // 2), np.where(four, (p0 + 2 * p1) // 3, 0)], 2)
    ix = (bits[..., None] >> (2 * np.arange(16)).astype(np.uint32) & 3).astype(np.int64); col = np.take_along_axis(P, ix[..., None].repeat(3, -1), 2); al = np.where((ix == 3) & ~four, 0, 255)
    if fmt == 0x87: al = np.stack([(a[..., i >> 1] >> (4 * (i & 1)) & 15) * 17 for i in range(16)], -1).astype(np.int64)
    if fmt == 0x88:
        a0, a1 = a[..., 0].astype(np.int64), a[..., 1].astype(np.int64); q = sum(a[..., 2 + i].astype(np.uint64) << np.uint64(8 * i) for i in range(6)); T = [a0, a1] + [np.where(a0 > a1, ((7 - i) * a0 + i * a1) // 7, ((5 - i) * a0 + i * a1) // 5 if i < 5 else (0 if i == 5 else 255)) for i in range(1, 7)]; T = np.stack(T, -1); ai = np.stack([(q >> np.uint64(3 * i) & np.uint64(7)).astype(np.int64) for i in range(16)], -1); al = np.take_along_axis(T, ai, -1)
    o = np.concatenate([col, al[..., None]], -1).reshape(bh, bw, 4, 4, 4).transpose(0, 2, 1, 3, 4).reshape(bh * 4, bw * 4, 4); return o[:h, :w].astype(np.uint8)
def swiz(w, h):
    x, y = np.meshgrid(np.arange(w), np.arange(h)); o = np.zeros((h, w), np.int64); s = 0; lw, lh = w.bit_length() - 1, h.bit_length() - 1
    for i in range(16):
        if i < lw: o |= (x >> i & 1) << s; s += 1
        if i < lh: o |= (y >> i & 1) << s; s += 1
    return o
def tex(m, r, u, level=0):
    t = info(r, u); base = (0xc0000000 if t['loc'] == 1 else 0x30000000) + t['off']; w, h, f = t['w'], t['h'], t['fmt']; o = 0
    for i in range(level): lw, lh = max(1, w >> i), max(1, h >> i); o += (lw + 3) // 4 * ((lh + 3) // 4) * (8 if f == 0x86 else 16) if f in (0x86, 0x87, 0x88) else lw * lh * (4 if f == 0x85 else 1)
    w, h = max(1, w >> level), max(1, h >> level)
    if f in (0x86, 0x87, 0x88): n = (w + 3) // 4 * ((h + 3) // 4) * (8 if f == 0x86 else 16); b = m.b(base + o, n); return t, dxt(b, w, h, f) if b else None
    if f in (0x85, 0x81):
        ps = 4 if f == 0x85 else 1; pit = t['pitch'] if t['ln'] else w * ps; b = m.b(base + o, pit * h)
        if not b: return t, None
        a = np.frombuffer(b, np.uint8).reshape(h, pit)[:, :w * ps].reshape(h, w, ps) if t['ln'] else np.frombuffer(b, np.uint8).reshape(h * w, ps)[swiz(w, h)]
        return t, a[..., [1, 2, 3, 0]] if ps == 4 else np.repeat(a, 4, -1)
    return t, None
