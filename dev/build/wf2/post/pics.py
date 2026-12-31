"""pics.py: saves the picture memories of frame1 as PNG (own folder out/), to see what they hold"""
from pm import *; from PIL import Image
m = M('frame1', None); O = '@BO3@/build/wf2/post/out/'
def argb(off, w, h, p): return m.arr(0xc0000000 + off, h * p // 4, '>u4').reshape(h, p // 4)[:, :w]
def png(a, n, sc=1): im = Image.fromarray(np.stack([a >> 16 & 255, a >> 8 & 255, a & 255], 2).astype(np.uint8)); (im.resize((im.width * sc, im.height * sc), 0) if sc > 1 else im).save(O + n + '.png')
def f16(off, w, h, p): return m.arr(0xc0000000 + off, h * p // 2, '>f2').reshape(h, p // 2)[:, :4 * w].reshape(h, w, 4).astype(np.float32)
for n, off, w, h, p in (('scene', 0xf80000, 960, 720, 0x1000), ('cc', 0x9c0000, 960, 720, 0x1000), ('fb0', 0x2900000, 1280, 1080, 0x1400), ('fb1', 0x23b0000, 1280, 1080, 0x1400), ('t520', 0x520000, 320, 180, 0xa00), ('hud6e', 0x6e0000, 1024, 544, 0x1000)):
    a = argb(off, w, h, p); png(a, n); print(n, 'alpha', np.unique(a >> 24)[:12], 'mean', (a >> 16 & 255).mean(), (a >> 8 & 255).mean(), (a & 255).mean())
for n, off, w, h in (('598', 0x598000, 320, 180), ('610', 0x610000, 160, 90), ('64c', 0x64c000, 160, 90), ('688', 0x688000, 80, 45), ('6b0', 0x6b0000, 80, 45)):
    x = f16(off, w, h, 0xa00); print(n, 'min', x.min((0, 1)), 'max', x.max((0, 1)), 'mean', x.mean((0, 1)))
c = m.arr(0xc2e50000, 32 * 1024, '>u4').reshape(1024, 32); s = m.arr(0xc6878380, 32 * 1024, '>u4'); print('cube', '%x' % c[0, 0], '%x' % c[1023, 31], 'src', '%x' % s[0])
z = m.arr(0xc0ca0000, 720 * 1024, '>f4').reshape(720, 1024)[:, :960]; print('depth copy', z.min(), z.max(), z[::120, ::160])
q = argb(0x1260000, 960, 720, 0x1400); print('z buffer', ['%08x' % v for v in q[::144, 480]])
