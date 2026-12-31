"""job.py: reference (python) of the job that draws big thin sprites of step 36 as meshes.  Walks list 19 of a recorded picture, gives back what has to be written: blocks and jump words."""
import sys, struct, math, collections
sys.path[:0] = ['@BO3@/build/wf2/vp', '@BO3@/build/wf2/mem', '@BO3@/build/wf2/mem/mesh']
import numpy as np
from frame import Mem
from meshcells import rects, tris, quads, fill
IO = 0x30000000; f32 = lambda v: struct.unpack('>f', struct.pack('>I', v))[0]; u32f = lambda f: struct.unpack('>I', struct.pack('>f', f))[0]
half = lambda h: float(np.frombuffer(struct.pack('<H', h), '<f2')[0])
POOL = {'frame3': 0x384d6500, 'frame2': 0x384d6500, 'frame1': 0x384d6500}; USED = {'frame3': 0x184000, 'frame2': 0x184000}
KIND = (23, 24, 25, 26, 27, 28, 30, 13, 29, 0, 1, 2, 7, 8, 9, 17, 14, 19)
def heads(m, pool, used):
    fd, num = m.u(pool + 8), m.u(pool + 12); H = [pool + 0x4000 * i for i in range(used >> 14)]
    H = [h for h in H if m.u(h + 8) == fd and m.u(h + 12) == num and m.u(h + 16) & 3 == 2][:18]; return dict(zip(KIND, H))
def alpha(m, off, loc, fmt, w, h, mip=0):
    """alpha of one mip level, 0..255, DXT1 / DXT5 only"""
    base = (0xc0000000 if loc == 1 else IO) + off
    for _ in range(mip): base += ((w + 3) >> 2) * ((h + 3) >> 2) * (8 if fmt == 0x86 else 16); w >>= 1; h >>= 1
    if w < 4 or h < 4: return None
    if fmt == 0x86:
        b = m.b(base, w * h // 2)
        if b is None: return None
        q = np.frombuffer(b, 'u1').reshape(-1, 8); c0 = q[:, 0].astype(int) | q[:, 1].astype(int) << 8; c1 = q[:, 2].astype(int) | q[:, 3].astype(int) << 8
        bits = np.unpackbits(q[:, 4:8], axis=1, bitorder='little').reshape(-1, 16, 2); i = bits[:, :, 0] + 2 * bits[:, :, 1]; a = np.where((c0 <= c1)[:, None] & (i == 3), 0, 255)
    elif fmt == 0x88:
        b = m.b(base, w * h)
        if b is None: return None
        q = np.frombuffer(b, 'u1').reshape(-1, 16); a0 = q[:, 0].astype(int); a1 = q[:, 1].astype(int); bits = np.unpackbits(q[:, 2:8], axis=1, bitorder='little').reshape(-1, 16, 3)
        i = bits[:, :, 0] + 2 * bits[:, :, 1] + 4 * bits[:, :, 2]; T = np.zeros((len(q), 8)); T[:, 0] = a0; T[:, 1] = a1; g = a0 > a1
        for k in range(2, 8): T[:, k] = np.where(g, ((8 - k) * a0 + (k - 1) * a1) / 7, ((6 - k) * a0 + (k - 1) * a1) / 5 if k < 6 else 0 if k == 6 else 255)
        a = np.take_along_axis(T, i.astype(np.int64), 1)
    else: return None
    return a.reshape(h // 4, w // 4, 4, 4).transpose(0, 2, 1, 3).reshape(h, w)
GMAX = 32
class Tex:
    """bitmaps of a picture with its grid: 32 x 32 cells per frame (never smaller than 4 texels), one texel of margin"""
    def __init__(s, A, cols, rows, A1=None):
        s.h, s.w = A.shape; s.cols, s.rows = cols, rows; s.fw, s.fh = s.w // cols, s.h // rows; s.gx, s.gy = min(GMAX, s.fw // 4), min(GMAX, s.fh // 4); B = np.pad(A > 0, 1, mode='wrap')      # clamp / neighbours: the margin sees the neighbour frame as well
        S = np.zeros((s.h + 3, s.w + 3), np.int64); S[1:, 1:] = B.cumsum(0).cumsum(1); cx, cy = s.fw // s.gx, s.fh // s.gy; nx, ny = s.cols * s.gx, s.rows * s.gy
        x0 = np.arange(nx) * cx; y0 = np.arange(ny) * cy; x1 = x0 + cx + 2; y1 = y0 + cy + 2
        C = (S[np.ix_(y1, x1)] - S[np.ix_(y0, x1)] - S[np.ix_(y1, x0)] + S[np.ix_(y0, x0)]) > 0
        s.map = C.reshape(rows, s.gy, cols, s.gx).transpose(0, 2, 1, 3)
        if A1 is not None:                                               # level 1 of the picture: its texels are 2 x 2, margin one of them; level 0 stands beside it with the margin that sampling at half size needs
            B = np.pad(np.kron(A1 > 0, np.ones((2, 2), bool)), 2, mode='wrap'); S = np.zeros((s.h + 5, s.w + 5), np.int64); S[1:, 1:] = B.cumsum(0).cumsum(1); x1 = x0 + cx + 4; y1 = y0 + cy + 4
            C = C | ((S[np.ix_(y1, x1)] - S[np.ix_(y0, x1)] - S[np.ix_(y1, x0)] + S[np.ix_(y0, x0)]) > 0); s.map2 = C.reshape(rows, s.gy, cols, s.gx).transpose(0, 2, 1, 3)
def coarse(K, f): g = K.shape; return K.reshape(g[0] // f, f, g[1] // f, f).any((1, 3)) if f > 1 else K
