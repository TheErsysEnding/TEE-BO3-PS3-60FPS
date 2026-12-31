"""glowsim.py [rec]: the whole colour correction of the picture with the programs themselves (numtest.run, 32 / 16 bit): the game's program with the half float glow against ours with the glow in two 8 bit pictures (glowp.py)"""
import os; os.environ.setdefault('OPENBLAS_NUM_THREADS', '1')
import sys; A = sys.argv[1:]; sys.argv = ['x']; sys.path[:0] = ['@BO3@/build/wf2/post', '@BO3@/src']
import numpy as np, ir, pbsets, forms13, glowp; from numtest import run; from fx import asm, words, IN; from pm import M
f32 = np.float32; m = M(A[0] if A else 'frame1', None); AT = IN.index('TEX0')
S = np.fromfile('@BO3@/build/wf2/post/sim/scene_f80000.raw', '>u4').astype(np.uint32).reshape(720, 1024)[:, :960]
g0 = np.frombuffer(m.rd(0xc0000000 + 0x64c000, 90 * 0xa00), '>f2').reshape(90, 0xa00 // 8, 4)[:, :160].astype(f32); cu = np.frombuffer(m.rd(0xc0000000 + 0x2e50000, 32 * 1024 * 4), '>u4').astype(np.uint32).reshape(32, 32, 32)
ch = lambda u, dec=False: np.stack([(lambda c: np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4) if dec and k < 24 else c)((u >> k & 255).astype(np.float64) / 255) for k in (16, 8, 0, 24)], -1).astype(f32)
cube = ch(cu); w8 = lambda f: np.floor(f * 256 + .5) / 256
def flat(t, near=False):
    """picture t (h, w, 4) as a texture: clamped edge, two-way linear, weights with 8 bits"""
    h, w = t.shape[:2]
    def r(c):
        u, v = c[0].astype(np.float64) * w - .5, c[1].astype(np.float64) * h - .5; x, y = np.floor(u).astype(int), np.floor(v).astype(int); fx, fy = w8(u - x)[:, None], w8(v - y)[:, None]; X = lambda i: np.clip(i, 0, w - 1); Y = lambda i: np.clip(i, 0, h - 1)
        return ((t[Y(y), X(x)] * (1 - fx) + t[Y(y), X(x + 1)] * fx) * (1 - fy) + (t[Y(y + 1), X(x)] * (1 - fx) + t[Y(y + 1), X(x + 1)] * fx) * fy).T.astype(f32)
    return r
def solid(c):
    q = c[:3].astype(np.float64) * 32 - .5; i = np.floor(q).astype(int); f = w8(q - i); o = 0; cl = lambda x: np.clip(x, 0, 31)
    for k in range(8): a, b, d = k & 1, k >> 1 & 1, k >> 2; o = o + ((f[0] if a else 1 - f[0]) * (f[1] if b else 1 - f[1]) * (f[2] if d else 1 - f[2]))[:, None] * cube[cl(i[2] + d), cl(i[1] + b), cl(i[0] + a)]
    return o.T.astype(f32)
def grid(w, h): y, x = np.mgrid[0:h, 0:w]; return np.stack([(x.ravel() + .5) / w, (y.ravel() + .5) / h, x.ravel() * 0., x.ravel() * 0. + 1], 1).astype(f32)
def split(g, trunc=0):
    """the second own pass: half float -> two 8 bit pictures"""
    h, w = g.shape[:2]; P = ir.load(asm(glowp.SPLIT)); c = grid(w, h); inp = {AT: np.concatenate([c[:, :2] * 0, c[:, :2]], 1)}; t = flat(g); n = w * h; res = {}
    R = [None]; import numtest
    def both():                                                 # numtest.run gives only H0: second run with the low part copied to H0
        a = run(P, inp, lambda u, x: t(x), n, trunc); from fx import asm as As; Q = ir.load(As(glowp.SPLIT.replace('MUL.X H0.xyz, R1, {0.00392156862745098}.x', 'MOV.X H0.xyz, H4'))); return a, run(Q, inp, lambda u, x: t(x), n, trunc)
    a, b = both(); q = lambda z: (np.floor(np.clip(z, 0, 1).astype(np.float64) * 255 + .5) / 255).T.reshape(h, w, 4).astype(f32); return q(a), q(b)
def colour(prog, tex, w=960, h=720, trunc=0):
    P = ir.load(prog); c = grid(w, h); o = []
    for k in range(0, len(c), 96000): o.append(run(P, {AT: c[k:k + 96000]}, tex, len(c[k:k + 96000]), trunc).T)
    return np.floor(np.clip(np.concatenate(o), 0, 1).astype(np.float64) * 255 + .5).astype(np.int16)
game = pbsets.orig(pbsets.CC, 448); game = game[:words(game)[1]]; cc8, ccg = asm(forms13.CC8), asm(glowp.CCG)
HALF = len(A) > 1 and A[1] == 'half'      # the chip hands out texels as half floats (measured 01:14 for 8 bit pictures; here for every read, also the filtered ones)
H_ = (lambda f: lambda c: f(c).astype(np.float16).astype(f32)) if HALF else (lambda f: f)
def compare(name, scene, g, trunc=0):
    sc = ch(scene, True); T0, T2 = H_(flat(g)), H_(flat(sc)); hi, lo = split(g, trunc); TH, TL = H_(flat(hi)), H_(flat(lo)); so = H_(solid); old = lambda u, a: {0: T0, 1: so, 2: T2}[u](a); new = lambda u, a: {0: TH, 1: so, 2: T2, 3: TL}[u](a); h, w = scene.shape
    a = colour(game, old, w, h, trunc); b = colour(ccg, new, w, h, trunc); d = np.abs(a - b).max(1); r = np.abs(a - colour(cc8, old, w, h, trunc)).max(1).max(); n = len(d)
    print('%-44s changed %6d of %d (%.2f %%), by more than 1: %d, more than 2: %d, largest %d; our old form: largest %d; glow up to %.2f' % (name, (d > 0).sum(), n, 100 * (d > 0).mean(), (d > 1).sum(), (d > 2).sum(), d.max(), r, g[..., :3].max())); return a, b
if __name__ == '__main__':
    compare('picture, rounding to nearest', S, g0); compare('picture, rounding towards zero', S, g0, 1); R = np.random.default_rng(3)
    for k, (s, amp) in enumerate(((.2, .5), (.2, 2.), (1, 4.), (.02, .05), (.5, 8.))):
        t = (R.random((720, 960, 3)) ** 2 * s * 255).astype(np.uint32); sc = t[..., 0] << 16 | t[..., 1] << 8 | t[..., 2]; y, x = np.mgrid[0:90, 0:160]; g = np.zeros((90, 160, 4), f32); g[..., 3] = 1
        for c in range(3): g[..., c] = (amp * np.abs(np.sin(x / (7 + 3 * c) + k) * np.cos(y / (5 + 2 * c)))).astype(np.float16)
        compare('made-up scene %d, glow to %g' % (k, amp), sc, g)
