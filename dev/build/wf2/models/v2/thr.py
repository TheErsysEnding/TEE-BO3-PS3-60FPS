"""thr.py [snap ..]: what the smallest draw (word 2 of the filter) costs and brings, per list, whole jobs in the interpreter: SPE time, triangles and draws that stay"""
import sys, struct, numpy as np; A = sys.argv[1:] or ['r20', 'fire']; sys.argv = ['x']; sys.path[:0] = ['@BO3@/build/wf2/models/v2']; sys.stdout.reconfigure(encoding='utf8', errors='replace', line_buffering=True)
import msim, jobrun as J; from msim import P32
MIN = [3, 7, 13, 25, 37, 61, 97, 151, 241, 451]
def multi(m, n, kind, mins):
    fd = m.u(0xe0be58); view = m.u(fd + 0xda2cc); B = [0] * 32; B[7] = J.RCD[n]; B[9:12] = [0x2552200, 0xe13740, 0xe137c0]; B[12] = fd; B[13] = fd + 0xda2d0 + 1872 * m.u(view + 388); B[14] = view
    if n == 'depth': B[15] = kind << 24
    else: B[15] = m.u(view + 1904) + 48 * kind; B[16] = 1 << 16 | (kind & 255) << 8 | kind & 255
    used = m.u(fd + 0xda268); s = msim.Script(); z = B[13] + 128 + 48 * kind; hd = m.u(z); keep = bytes(m.arr(hd, 0x4000, np.uint8)); st = J.SYM['st']
    for i, v in enumerate(mins):
        img = open(J.H + 'hook/%s%s_%s.img' % (n, J.SUF, 'n'), 'rb').read(); s.L(0, bytes(0x4000)); s.L(0x4000, img); s.L(0x4000 + len(img), bytes(0x40000 - 0x4000 - len(img))); s.L(0x3f80, P32(*B)); s.M(J.EA, J.blob(13, h2=v)); s.R(0, 0x3fffc); s.R(1, 0x3ffd0, 0x3ffd0 - 0x30000); s.R(3, *[0x3f80] * 4)
        s.M(hd, keep); s.M(z + 4, P32(hd + 0x3ff0, hd + 0x80)); s.M(fd + 0xda268, P32(used)); s.X(0x4000, v, 60); s.D(fd + 0xda260, 16, v); s.d(st, 64, v)
    O, txt, rc = msim.run('j' + n + J.SUF + 'n', m.regions() + [('-', 0x03f00000, 0x1000, 0)], s, 'thr_' + n, dict(SECS=300)); assert rc == 0, txt[-1500:]
    o0 = J.job(m, n, kind, 'o', fd=fd)[0][2]; print('%s list %d: job without filter %.3f ms' % (m.name if hasattr(m, 'name') else '', kind, o0 / 3.192e6))
    for i, v in enumerate(mins):
        x, c, t = O[3 * i:3 * i + 3]; t = struct.unpack('>16I', t[2]); print('   from %3d indices: + %.3f ms SPE, %4d draws tried, triangles in them %6d -> %6d (away %6d), empty draws %4d, memory %x' % (v, (x[2][2] - o0) / 3.192e6, t[1], t[2], t[3], t[2] - t[3], t[5], struct.unpack('>4I', c[2])[2] - used))
if __name__ == '__main__':
    for a in A:
        m = J.Mem(a); print('==', a)
        for n, k in (('depth', 29), ('depth', 30), ('sm', 1), ('sm', 8), ('bsp', 0), ('bsp', 7)): multi(m, n, k, MIN)
