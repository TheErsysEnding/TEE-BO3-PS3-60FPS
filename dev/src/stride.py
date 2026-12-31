"""stride.py name thread lo hi: step width of the object array behind the missing addresses (concentration of ea mod step)"""
import sys, json, collections; AA = sys.argv[1:]; sys.argv = ['x', AA[0], AA[1]]
exec(open('@BO3@/src/dataprof.py', encoding='utf8').read().split("if __name__ == '__main__':")[0])
lo, hi = int(AA[2], 16), int(AA[3], 16); E = np.array([s[2] for s in S if s[2] and lo <= s[2] < hi]); print(len(E), 'Adressen, %.3f ms' % (len(E) * S[0][3]))
best = []
for st in range(0x80, 0x2400, 4):
    m = (E - lo) % st; h = np.bincount(m // 8, minlength=st // 8 + 1).astype(float); n = len(h); best.append((((h ** 2).sum() * n / len(E) ** 2), st))
best.sort(reverse=True); print('Schritt: Buendelung', [('%x' % s, round(b, 1)) for b, s in best[:14]])
