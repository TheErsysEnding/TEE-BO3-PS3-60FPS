"""checks vp_figpos: every figure program the converter does not know keeps its outputs, and its position has the same bits as the one of a new figure program"""
import sys; sys.path[:0] = ['@BO3@/build/wf2/vp']
from mktab import *; from check1 import verts, consts
if __name__ == '__main__':
    print(cc()); R, P = blocks('fire'); native(R, 'in3.bin'); T = open(D + 'tab_dual5.bin', 'rb').read(); open(D + 'tab3.in', 'wb').write(struct.pack('<%dI' % (len(T) // 4), *struct.unpack('>%dI' % (len(T) // 4), T))); print(wsl('./test run in3.bin tab3.in out3.bin fig')); o = open(D + 'out3.bin', 'rb').read(); k = 0; N = {}
    for a in R: r, nw = struct.unpack_from('<2I', o, k); w = list(struct.unpack_from('<%dI' % nw, o, k + 8)); k += 8 + 4 * nw; N[a] = (r >> 16, r & 0xffff, w)
    n = 3000; V = verts(n, 60); rng = np.random.default_rng(3); C = rng.uniform(.1, 1, (512, 4)).astype(np.float32); C[437] = (-4.39, -.0347, .075, -.0013863); C[:366] = rng.uniform(-1, 1, (366, 4)).astype(np.float32); C[2:366:1, 3] *= 100; C[376:380] = np.eye(4, dtype=np.float32); C[379, :3] = (857, -5331, 128)
    def calc(w):
        p = parse_block(lambda x: w[x // 4 - 16] if 0 <= x // 4 - 16 < len(w) else None, 64); E = C.copy()
        for q, v in p[1].items(): E[q >> 2, q & 3] = f32(v)
        c = [decode(x) for x in p[0]]; return p, [run(c, V, E, b, tex=lambda x, i: E[np.clip(np.nan_to_num(np.floor(x[:, 0] * 1024)).astype(int), 0, 365)])[0] for b in (2, 0)]
    ref = calc(N[0x33138830][2])[1]; assert N[0x33138830][0] == 2; cnt = collections.Counter()
    for a in R:
        kd, m, w = N[a]; fig = any((x[1] >> 22 & 31) == 25 for x in P[a][0])
        if not fig: assert kd in (0, 1, 3), hex(a); continue
        cnt[kd] += 1
        p1, o1 = calc(R[a]); p2, o2 = calc(w); assert [x for x in p1[2] if x[0] in (0x1ff0, 0x1ef8)] == [x for x in p2[2] if x[0] in (0x1ff0, 0x1ef8)] and w[-1] == 0x20000
        for b in (0, 1):
            zsh = any(i.out == 0 and (i.vm if i.vout else i.sm) != 15 for i in map(decode, p1[0])); H, G = o2[b][0], ref[b][0]; q = [0, 1, 3] if zsh else [0, 1, 2, 3]; same = (H[:, q].view(np.uint32) == G[:, q].view(np.uint32)).all(); assert same, ('%x position differs from the known figures' % a, b, np.abs(H - G).max())
            if kd == 4:
                assert set(o1[b]) == set(o2[b])
                for r in o1[b]:
                    d = np.abs(o1[b][r] - o2[b][r]) / np.maximum(1e-3, np.abs(o1[b][r])); assert np.nan_to_num(d).max() < 2e-3, ('%x' % a, r, d.max())
        if kd == 4: print('%x %d -> %d instructions, all outputs kept, position bits like the known ones%s' % (a, len(p1[0]), len(p2[0]), ' (x, y, w; depth shifted by the program)' if zsh else ''))
    print(dict(cnt), '(2 = rewritten, 4 = only the position, 0 = left alone)')
