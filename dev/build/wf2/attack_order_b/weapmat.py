"""weapmat.py: the weapon's matrix (step 14) out of the camera record: view x projection with the near plane +0x134, same routine as for c375, bit for bit against the console's command memory"""
import sys, io, contextlib; sys.path.insert(0, '@BO3@/build/wf2/attack_order_b')
with contextlib.redirect_stdout(io.StringIO()): import c375b
from c375b import D, np
from spu import fa, fm, fma, tr
def rowmat(v, M):
    """row v (4) times matrix M (4 x 4) like the job: (v0 * M0 , v2 fused) + (v1 * M1 , v3 fused)"""
    return fa(fma(v[2], M[2], fm(v[0], M[0])), fma(v[3], M[3], fm(v[1], M[1])))
def matmul(A, B): return np.stack([rowmat(A[i], B) for i in range(4)])
if __name__ == '__main__':
    n01 = np.float64(np.float32(.1))
    for name, r, e, vm, pm, S in D:
        e1 = np.append(e[:3], 1.0); a = rowmat(e1, r); print(name, 'figures: last row exact', bool((a == S[4.0][0][3]).all()))
        P = pm.copy(); P[3, 2] = n01; W = matmul(vm, P); W4 = matmul(vm, pm); print('   camera record = view x projection by this routine:', (W4 == r).astype(int).tolist())
        L = np.concatenate([W[:3], rowmat(e1, W)[None]]); 
        for x in S.get(n01, [])[:3]: print('   weapon equal:', (L == x).astype(int).tolist(), 'last row written', x[3].tolist(), 'mine', L[3].tolist())
