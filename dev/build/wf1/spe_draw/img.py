"""img.py: takes the images of my five SPE programs out of the measuring build (zm_t35s.elf) and out of the original; writes spe/<name>.bin (measuring build), spe/<name>.orig.bin, listings spe/<name>.s"""
import sys, struct, re, subprocess, os
sys.path.insert(0, '@BO3@/src')
from elfppc import Elf
import bisect
N = ['r_shaderpatch_ps3', 'r_draw_depth', 'r_draw_lit', 'r_draw_lit_bsp', 'r_draw_lit_static_model', 'r_model_skin', 'dobj_skin']
def mods(e, reg=0x967dec):
    own = lambda a: e.starts[bisect.bisect_right(e.starts, a) - 1]; L = {}
    for c in e.calls.get(reg, []):
        R = {}
        for x in range(max(own(c), c - 400), c, 4):
            w = e.u(x); op = w >> 26; d = w >> 21 & 31; r = w >> 16 & 31; i = ((w & 0xffff) ^ 0x8000) - 0x8000
            if op in (14, 15) and r == 0: R[d] = (i << (16 if op == 15 else 0)) & 0xffffffff
            elif op in (12, 13, 14) and r in R: R[d] = (R[r] + i) & 0xffffffff
            elif op == 24 and d in R: R[r] = R[d] | w & 0xffff
        try: n = e.cs(R[4])
        except Exception: n = '?'
        L[n] = (R.get(7, 0), R.get(8, 0), R.get(3, 0), c)
    return L
def data(p, a, n):
    f = open(p, 'rb').read(); h = struct.unpack_from('>Q', f, 32)[0]
    for i in range(struct.unpack_from('>H', f, 56)[0]):
        t, fl, o, v, q, fs, ms, al = struct.unpack_from('>IIQQQQQQ', f, h + 56 * i)
        if t == 1 and v <= a < v + fs: return f[o + a - v:o + a - v + n]
OD = '@SDK@/cell/host-win32/spu/bin/spu-lv2-objdump.exe'
def dis(b, out, base=0x4000):
    open('t/x.bin', 'wb').write(b); t = subprocess.run([OD, '-D', '-b', 'binary', '-m', 'spu', '--adjust-vma=0x%x' % base, 't/x.bin'], capture_output=True, text=True).stdout; L = []
    for l in t.splitlines():
        m = re.match(r'\s*([0-9a-f]+):\t((?:[0-9a-f]{2} ){4})\t?(.*)', l)
        if m: L.append('%5s: %s  %s' % (m[1], m[2].replace(' ', ''), re.sub(r'\s*#.*', '', m[3].replace('\t', ' ')).replace('$', 'r')))
    open(out, 'w', newline='\n').write('\n'.join(L) + '\n')
if __name__ == '__main__':
    A, B = '@BO3@/input/EBOOT.elf', '@BO3@/build/patch/zm_t35s.elf'; ma, mb = mods(Elf(A)), mods(Elf(B))
    for n in N:
        a, z, r, c = ma[n]; b, z2, r2, c2 = mb[n]; x = data(A, a, z); y = data(B, b, z2); assert z == z2 and r == r2
        d = [i for i in range(0, z, 4) if x[i:i + 4] != y[i:i + 4]]
        print('%-26s orig %x  t35s %x size %d record %x  different words %d: %s' % (n, a, b, z, r, len(d), ' '.join('%x' % (0x4000 + i) for i in d[:60])))
        open('spe/%s.bin' % n, 'wb').write(y); open('spe/%s.orig.bin' % n, 'wb').write(x); dis(y, 'spe/%s.s' % n)
