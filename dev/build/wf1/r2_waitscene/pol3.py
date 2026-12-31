"""pol3.py snap: what would longer fetches save?  M bank with NM lines, P with NP; mode = how many neighbour lines come along (1 = line alone, 2 = the pair x, x^1, 4 = block of four)"""
import sys, collections; from dma import read, fn; from patch_sites import SITES; from pol2 import PL
def sim(J, NM, NP, gm, gp, blocks=()):
    miss = by = 0; S = collections.Counter(); base = 0
    for n, h, L in J:
        M = [0] * NM; P = [0] * NP
        for c, l, ea, k, pc, r0, r1, cy in L:
            r0 &= 0x3ffff
            if c == 0xfff0: continue
            if c == 0x40 and (r0 in SITES or r0 in blocks):
                B, N, g = (P, NP, gp) if r0 in PL else (M, NM, gm)
                if r0 in blocks: base += 1
                for x in range(ea >> 7, ((ea + k - 1) >> 7) + 1):
                    if B[x % N] != x:
                        miss += 1; by += 128 * g; S[r0] += 1
                        for y in range(x & -g, (x & -g) + g): B[y % N] = y
                continue
            if c in (0x20, 0x21, 0xb4):
                if c == 0xb4: k = 4
                for x in range(ea >> 7, ((ea + k - 1) >> 7) + 1):
                    if M[x % NM] == x: M[x % NM] = 0
                    if P[x % NP] == x: P[x % NP] = 0
                if c == 0xb4 and fn(pc) == 0x20ba8:
                    if ea >> 7 == 0x2612d80 >> 7: P = [0] * NP
                    elif ea >> 7 != 0x2612e00 >> 7: M = [0] * NM; P = [0] * NP
                elif c == 0xb4 and fn(pc) not in (0x20958, 0x218d8): M = [0] * NM; P = [0] * NP
    return miss, by, S, base
if __name__ == '__main__':
    J = read(sys.argv[1])
    for NM, NP, gm, gp in ((256, 64, 1, 1), (256, 64, 2, 1), (256, 64, 2, 2), (256, 64, 4, 2), (256, 64, 4, 4), (256, 128, 4, 8), (512, 128, 4, 8), (512, 128, 2, 4)):
        m, b, S, _ = sim(J, NM, NP, gm, gp); print('M %d P %d, lines at once %d / %d: fetches %d, %.0f KB' % (NM, NP, gm, gp, m, b / 1024), [('%x' % k, v) for k, v in S.most_common(8)])
