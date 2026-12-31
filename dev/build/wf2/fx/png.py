"""png.py folder [files ...]: the raw pictures of rsxsim -dump as PNG (colour, depth, float); with two files a.raw b.raw and the word diff: difference times 16"""
import sys, os, re, glob, numpy as np; from PIL import Image
def load(fn):
    m = re.search(r's(\d+)_([0-9a-f]{8})_(\d+)x(\d+)_([a-z])([AB])\.raw$', fn); w, h, k = int(m[3]), int(m[4]), m[5]; d = np.fromfile(fn, np.uint8)
    if k == 'c': return d.reshape(h, w, 4)[:, :, 1:4], d.reshape(h, w, 4)[:, :, 0]
    if k == 'z':
        v = d.reshape(h, w, 4).view('>u4')[:, :, 0].astype(np.uint32); z = ((v >> 8) << 7).view(np.float32); return z, (v & 255).astype(np.uint8)
    if k == 'f': return np.nan_to_num(d.reshape(h, w, 8).view('>f2').astype(np.float32)[:, :, :3]), None
    return d.reshape(h, w, 4).view('>f4')[:, :, 0].astype(np.float32), None
def pic(fn):
    a, b = load(fn)
    if a.dtype == np.uint8: return a
    a = np.nan_to_num(a, posinf=0, neginf=0)
    if a.ndim == 2: a = np.where(a > 0, np.clip(255 + 14 * np.log2(np.maximum(a, 1e-9)), 1, 255), 0)      # depth: logarithm
    else: a = np.clip(a, 0, 1) * 255
    return a.astype(np.uint8)
if __name__ == '__main__':
    A = sys.argv[1:]
    if A[0] == 'diff': a, b = pic(A[1]).astype(int), pic(A[2]).astype(int); Image.fromarray(np.clip(abs(a - b) * 16, 0, 255).astype(np.uint8)).save(A[3]); sys.exit()
    for f in (A[1:] or glob.glob(A[0] + '/*.raw')): Image.fromarray(pic(f)).save(f[:-4] + '.png')
