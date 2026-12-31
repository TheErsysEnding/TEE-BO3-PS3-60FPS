"""recrun.py build | rec [step ..] [patch]: lit.bin + filt.bin over the complete recorded lists of the job r_draw_lit (steps 14 and 15 of frame2 / frame3), in memory laid out like in the game.
Compares old and new list like litrun.py (own calculation in double precision) and writes spu/<rec>_all.patch = spu/<rec>.patch (first part) + these changes for the simulator."""
import sys, os, struct, numpy as np; sys.stdout.reconfigure(encoding='utf8', errors='replace', line_buffering=True)
sys.path[:0] = ['@BO3@/build/wf2/models/v2', '@BO3@/build/wf2/models/v2/lit']; import msim, mkjob, jobrun as J; from msim import P32; from lists import lists; from tfilt import job, before, OREG
H = '@BO3@/build/wf2/models/v2/'; FD = 0x01000000; EA = 0xd98000; FN = os.path.getsize(H + 'filt/filt.bin'); FIN = 0x1f2c0; C0 = 0x190000; N = 0x380000
class RM:
    """memory of a recording with the interface of jobrun.Mem"""
    def __init__(s, m): s.m = m
    def arr(s, a, n, t='>u4'): return s.m.arr(a, n, t)
    def u(s, a): return int(s.m.arr(a, 1, '>u4')[0])
if __name__ == '__main__':
    A = sys.argv[1:]
    if A[0] == 'build':
        open(H + 'lit/stop.img', 'wb').write(P32(0x307fff80, 0, 0, 0)); mkjob.make('jlits', ['%sfilt/filt.bin@27000' % H, '%slit/lit.bin@24800' % H, '%slit/stop.img@%x' % (H, FIN)]); sys.exit()
    rec = A[0]; ST = [int(x) for x in A[1:] if x.isdigit()] or [15, 14]; m, R, g = lists(rec); rm = RM(m); base = min(L['head'] for L in R); d = open(H + 'spu/%s.patch' % rec, 'rb').read(); k0, a0, n0 = struct.unpack_from('>3I', d); assert (k0, a0) == (0, base + C0); used0 = C0 + (n0 + 127 & ~127)
    s = msim.Script(); s.M(FD + 0xca500, P32(0, 0, base, 0)); s.M(FD + 0xda268, P32(used0)); before(s); s.M(EA, J.blob(61)[:FN] + open(H + 'lit/lit.bin', 'rb').read()); LL = []
    for st in ST:
        L = max(R, key=lambda L: L['steps'].get(st, 0)); LL.append(L); s.L(0x3f80, job(st)[:120] + P32(0xb81e80, 0x20680)); s.L(0x33200, P32(0, 0, L['end'], 0, 0, L['head'], 0, 0)); s.R(0, 0x3fffc); s.R(1, 0x3ffd0, 0x3ffd0 - 0x30000); s.R(3, *[0x33200] * 4); s.R(6, *[EA + FN] * 4); s.X(0x24800, st, 60); s.d(0, 0x40000, 'ls%d' % st)
    s.D(FD + 0xda260, 16, 'cnt'); s.D(base, N, 'pool'); F = '@BO3@/logs/snap/%s/frame.cmd' % rec; regs = [(F, r[0], r[1], r[3]) for r in m.R if r[2] is m.R[0][2]] + [('-', FD, 0x100000, 0), ('-', 0xd90000, 0x20000, 0), OREG, ('-', 0xb80000, 0x30000, 0)]          # b81e80: the driver loads the job's program again at the end (here: zeros)
    O, txt, rc = msim.run('jlits', regs, s, 'q_' + rec, dict(SECS=100)); assert rc == 0, txt[-2500:]; get = {o[1]: o[2] for o in O}; used = struct.unpack('>4I', get['cnt'])[2]; new = np.frombuffer(get['pool'], '>u4'); old = np.array(m.arr(base, N // 4, '>u4')); PA = []; ch = np.nonzero(old[:C0 // 4] != new[:C0 // 4])[0]
    for st, L in zip(ST, LL):
        a = J.follow(rm, base, old, L['head']); b = J.follow(rm, base, new, L['head']); T = J.compare(rm, a, b, base, new); st_ = struct.unpack_from('>16I', get['ls%d' % st], J.SYM['st']); X = get[st]; print('%s step %d: %d pieces, %s; %.3f ms SPE, %d transfers; st %s' % (rec, st, len(L['spans']), dict(T), X[2] / 3.192e6, X[6], st_))
        for i in range(len(a) - 4):
            if a[i][1] == 0x41714 and a[i + 1][1] == 0x8181c and a[i + 2][1:] == (0x41808, (5,)):
                q = (a[i][0] - base) // 4; e = (a[i + 4][0] - base) // 4 + 2
                if (old[q:e] != new[q:e]).any(): PA.append((a[i][0], new[q:e].tobytes())); ch = ch[(ch < q) | (ch >= e)]
    assert len(ch) == 0, 'words outside of draws changed'; print('command memory %x -> %x; %d changed draws; nothing else changed' % (used0, used, len(PA)))
    with open(H + 'spu/%s_all.patch' % rec, 'wb') as f:
        f.write(d); f.write(P32(0, base + used0, used - used0) + get['pool'][used0:used])
        for x, b in PA: f.write(P32(1, x, len(b)) + b)
