"""collision pieces: only as many as 640708 reads (groups of 64224c, pieces of 40ae50), both snapshots"""
import sys, os, struct, hashlib; D = '@BO3@/build/wf1/attack_r2_server/'; sys.path[:0] = [D + 'ppc']; os.environ['OPENBLAS_NUM_THREADS'] = '1'; import ppcrun
def take(snap):
    m = ppcrun.Machine(ppcrun.BASE, snap='@BO3@/logs/snap/' + snap); m.quiet(); m.thread('server'); m.map(0x40000000, 0x1000); o = {}
    for i in range(1884):
        a = 0x12c71f0 + 196 * i; q = m.read(a, 196); u = struct.unpack('>49I', q); sh = u[30]
        if not u[0] or not q[188] or not sh: continue
        r = m.call(0x64224c, sh, 0x40000000, check=False); g = r.r3 & 0xffffffff if r.ok else 0; p = m.r32(0x40000000); n = 0; L = []
        for k in range(min(g, 64)): x = m.call(0x40ae50, p + 112 * k, check=False); c = x.r3 & 0xffffffff if x.ok else 0; L.append(c); n += c
        m.reset(); o[i] = (tuple(L), m.read(u[20], 36 * n) if n and u[20] else b'', m.read(sh + 40, 4))
    m.close(); return o
A, B = take('fire'), take('r20c'); print('models with shapes', len(A), len(B), 'pieces', sum(sum(x[0]) for x in A.values()), 'different', [(i, A[i][0], B[i][0]) for i in A if A[i] != B.get(i)][:10], len([1 for i in A if A[i] != B.get(i)]))
