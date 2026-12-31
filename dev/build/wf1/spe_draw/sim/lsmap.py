"""lsmap.py snap..: which parts of the local store the jobs of my programs touch (all jobs of the snapshots together) -> out/lsmap.pkl"""
import sys, pickle; sys.path.insert(0, '@BO3@/build/wf1/spe_draw/sim'); from draw import *
M = {}
for sn in sys.argv[1:] or ('fire', 'r20c'):
    S = DSim(sn); m = S.m; real = S.spu
    def spu(j, prog, size, a):
        n = S.name(j)
        if n not in DR: return real(j, prog, size, a)
        m.call(SPUOPT, 10); r = real(j, prog, size, a); m.call(SPUOPT, 10); b = open(D + 'sim/out/lsmap.bin', 'rb').read(); q = M.setdefault(n, [bytearray(0x4000), 1 << 32, 0])
        for i in range(0x4000): q[0][i] |= b[i]
        q[1] = min(q[1], struct.unpack_from('<I', b, 0x4000)[0]); q[2] = size; return r
    S.spu = spu; S.picture(); S.rest(); m.close()
pickle.dump(M, open(D + 'sim/out/lsmap.pkl', 'wb'))
for n, (b, sp, size) in M.items():
    print('%s image 4000..%x lowest stack %x' % (n, 0x4000 + size, sp)); i = 0; L = []
    while i < 0x4000:
        k = i
        while k < 0x4000 and bool(b[k]) == bool(b[i]): k += 1
        if k - i >= 16 or b[i]: L.append((i * 16, k * 16, b[i] != 0))
        i = k
    # join small gaps
    J = []
    for a, e, u in L:
        if J and J[-1][2] == u: J[-1][1] = e
        else: J.append([a, e, u])
    for a, e, u in J:
        if e - a >= 0x100 or not u: print('   %5x..%5x %s %s' % (a, e, 'used' if u else 'FREE', '' if not u else ''.join(sorted({'r' if x & 1 else '' for x in b[a >> 4:e >> 4]} | {'w' if x & 2 else '' for x in b[a >> 4:e >> 4]} | {'P' if x & 4 else '' for x in b[a >> 4:e >> 4]} | {'G' if x & 8 else '' for x in b[a >> 4:e >> 4]}))))
