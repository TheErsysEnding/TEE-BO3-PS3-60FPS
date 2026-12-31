"""twin2.py: places in the map where part B may show another solid surface than the game does: small surface S that comes AFTER its partner P in the depth pass (higher number) and lies completely on it"""
import numpy as np
src = open('@BO3@/build/wf2/attack_cond/twin.py', encoding='utf8').read().split("if __name__ == '__main__':")[0]; exec(src)
w = dict(np.load('out/twin_solid.npy').tolist()); ar = np.zeros(n); np.add.at(ar, S, A / 2); L = [(k, j) for k, j in w.items() if k > j]
verts = lambda k: {tuple(x) for x in np.round(T[S == k].reshape(-1, 3), 3).tolist()}
print('places', len(L), 'with another material', sum(1 for k, j in L if mat[k] != mat[j]), '; corners the same', sum(1 for k, j in L if verts(k) <= verts(j)), '; both', sum(1 for k, j in L if mat[k] != mat[j] and verts(k) <= verts(j)))
def name(m):
    # material name: first pointer of the material
    q = rd(int(m), 4); p = int(np.array(q).view('>u4')[0]); b = bytes(rd(p, 64)) if rd(p, 1) is not None else b''; return b.split(b'\0')[0].decode('latin1')
for q, k, j in sorted(((float(ar[k]), k, j) for k, j in L), reverse=True):
    if mat[k] != mat[j] or q > 1000: c = T[S == k].reshape(-1, 3); nn = N[S == k][0]; print('S %d on P %d: triangles %d, area %.0f, centre %s, normal %s, corners %s, materials %s / %s' % (k, j, tri[k], q, np.round(c.mean(0), 1).tolist(), np.round(nn, 2).tolist(), 'the same' if verts(k) <= verts(j) else 'other', name(mat[k]), name(mat[j])))
