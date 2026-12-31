"""modeldata.py: do the data that the bone questions read behind a model (bone information, parents, collision pieces, shapes, attach data) ever change while the game runs? Same model slot with the same pointers in both snapshots: all bytes compared."""
import sys, os, struct; D = '@BO3@/build/wf1/attack_r2_server/'; sys.path[:0] = [D + 'ppc']; os.environ['OPENBLAS_NUM_THREADS'] = '1'; import ppcrun
def take(snap):
    m = ppcrun.Machine(ppcrun.BASE, snap='@BO3@/logs/snap/' + snap); o = {}
    for i in range(1884):
        a = 0x12c71f0 + 196 * i; q = m.read(a, 196); u = struct.unpack('>49I', q); n, root = q[188], q[189]
        if not u[0] or not n: continue
        rd = lambda p, k: m.read(p, k) if p and k > 0 and m.mapped(p, k) else b''
        info = rd(u[22], 44 * n); par = rd(u[2], n - root); sh = u[30]; shp = b''; pc = b''
        if sh:
            shp = rd(sh, 48); cnt = 0
            try:
                np_, pp = struct.unpack_from('>II', shp, 0); r = m.call(0x64224c, sh, 0x40000000) if 0 else None
            except struct.error: pass
        pc = rd(u[20], 36 * 64) if u[20] else b''
        o[i] = (q, info, par, shp, pc)
    m.close(); return o
A, B = take('fire'), take('r20c'); both = [i for i in A if i in B]; same = [i for i in both if A[i][0][:4] == B[i][0][:4] and A[i][0][88:92] == B[i][0][88:92] and A[i][0][120:124] == B[i][0][120:124]]
print('models', len(A), len(B), 'in both', len(both), 'with the same three pointers', len(same))
for k, n in enumerate(('model itself', 'bone information', 'parents', 'shapes head', 'collision pieces (64)')):
    d = [i for i in same if A[i][k] != B[i][k]]; print(' %-24s different in %d of %d models' % (n, len(d), len(same)), [(i, [j for j, (x, y) in enumerate(zip(A[i][k], B[i][k])) if x != y][:6]) for i in d[:4]])
