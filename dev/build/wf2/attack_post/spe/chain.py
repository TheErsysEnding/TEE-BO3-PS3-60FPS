"""chain.py: longest chains of surfaces that follow each other in the list of the far sun map (old draws), with the record address of the first"""
import sys; sys.argv = ['x', 'r20']; sys.path.insert(0, '@BO3@/build/wf2/attack_post/spe'); from cmpspe import *
F, nd, w, c, big, e, H = run('old', 24); X = []; i = 0
while i < len(H):
    j = i
    while j + 1 < len(H) and H[j + 1][1] == H[j][1] + 2 * H[j][0] and H[j + 1][2] == H[j][2]: j += 1
    if j > i: X.append((j - i + 1, i, H[i][1], sum(h[0] for h in H[i:j + 1])))
    i = j + 1
X.sort(reverse=True); print(X[:6])
lo, hi = 0x34c74410, 0x34f52e70; R = {}
base = min(h[1] for h in H)
for a in range(lo, hi, 96): R.setdefault(int(S.u32(a + 60)), a)
# index buffer base: take it from the draws: first index of a record with the same count
import collections
C = collections.Counter(); cnt = {int(S.u32(a + 60)): 3 * (int(S.u32(a + 56)) & 0xffff) for a in range(lo, hi, 96)}
ks = sorted(cnt)
inv = collections.defaultdict(list)
for k in ks: inv[cnt[k]].append(k)
for n, ad, call in H:
    if len(inv.get(n, ())) and len(inv[n]) < 40:
        for k in inv[n]: C[ad - 2 * k] += 1
b = C.most_common(2); print('index base', [(hex(x), y) for x, y in b]); b = b[0][0]
X = [x for x in X if (x[2] - b) % 2 == 0 and (x[2] - b) // 2 in R]
for k, i, ad, n in X[:8]: print('chain of %d surfaces, %d indices, record %x, position %d of %d' % (k, n, R[(ad - b) // 2], i, len(H)))
