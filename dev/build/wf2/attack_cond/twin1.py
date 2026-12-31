"""twin1.py: from the pairs of twin.py only those where BOTH surfaces are drawn in the depth pass (solid level surfaces); how many are in view in the two pictures?"""
import io, contextlib, numpy as np, collections
src = open('@BO3@/build/wf2/attack_cond/twin.py', encoding='utf8').read().split("if __name__ == '__main__':")[0]
exec(src)
D_ = {}
for f in ('r20', 'fire'): D_[f] = {int(l.split('.')[0], 16) for l in open('@BO3@/build/wf2/attack_cond/out/surf_%s.txt' % f)}
U = D_['r20'] | D_['fire']; solid = max(U) + 1; mats = {int(mat[k]) for k in U}
print('drawn in the depth pass of the two pictures: %d surfaces, numbers %d..%d; materials %d' % (len(U), min(U), max(U), len(mats)))
# materials that occur in the depth pass and materials of surfaces beyond the last drawn one
below = {int(mat[k]) for k in range(solid) if tri[k]}; above = {int(mat[k]) for k in range(solid, n) if tri[k]}; print('materials below / above that number', len(below), len(above), 'in both', len(below & above))
whole = dict(np.load('out/twin_whole.npy').tolist()); small = (tri > 0) & (tri <= 4)
# partner has to be solid too: look again only among solid surfaces
keep = S < solid; T2, S2, N2, DD = T[keep], S[keep], N[keep], D[keep]; C = cover(T2, S2, N2, DD, W, small, 0.002); F = collections.defaultdict(list)
for i in np.nonzero(small[S2])[0]: F[S2[i]].append(C[i])
full = {k: np.concatenate(v) for k, v in F.items()}; w = {int(k): collections.Counter(v.tolist()).most_common(1)[0][0] for k, v in full.items() if (v >= 0).all()}
ar = np.zeros(n); np.add.at(ar, S, A / 2)
# identical vertices = exactly equal depth on the chip in any case
def verts(k): return {tuple(x) for x in np.round(T[S == k].reshape(-1, 3), 3).tolist()}
same = sum(1 for k, j in w.items() if verts(k) <= verts(j)); other = {k: j for k, j in w.items() if mat[k] != mat[j]}
print('small solid surfaces %d; completely on another SOLID one %d (%.2f %%), area %.0f of %.0f; with another material %d; corners are corners of the partner too: %d' % (small[:solid].sum(), len(w), 100 * len(w) / small[:solid].sum(), sum(ar[k] for k in w), ar[:solid][small[:solid]].sum(), len(other), same))
print('of them drawn in r20 / fire:', [k for k in w if k in D_['r20']], [k for k in w if k in D_['fire']])
big = sorted(((round(float(ar[k])), k, w[k], int(tri[k]), bool(mat[k] == mat[w[k]])) for k in w), reverse=True)[:25]; print('largest (area in square units, surface, partner, triangles, same material):', big)
big = sorted(((round(float(ar[k])), k, w[k], int(tri[k])) for k in other), reverse=True)[:25]; print('largest with another material:', big)
np.save('out/twin_solid.npy', np.array(sorted(w.items())))
