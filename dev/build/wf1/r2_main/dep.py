"""dep.py snap fn site : which steps before site write what it reads (W->R), read what it writes (R->W) or write the same (W->W); [after=1] the steps behind it"""
import sys; sys.path.insert(0, '@BO3@/build/wf1/r2_main'); from step import load
A = [x for x in sys.argv[1:] if '=' not in x]; O = dict(x.split('=') for x in sys.argv[1:] if '=' in x)
def rset(R): return {p for a, b in R for p in range(a >> 4, (b + 15) >> 4)}
def wset(W): return {a + i for a, o, n in W for i in range(len(n)) if o[i] != n[i]}
def show(s, k=8):
    g = []
    for x in sorted(s):
        if g and x - g[-1][1] <= 1: g[-1][1] = x
        else: g.append([x, x])
    return ' '.join('%x-%x' % (a, b + 1) for a, b in g[:k]) + (' ... %d pieces' % len(g) if len(g) > k else '')
STK = (0xd0000000, 0xd0060000); JUNK = (0xe464d8, 0xe464e0), (0xe46840, 0xe46848)
def nos(s, sh=0): return {x for x in s if not STK[0] >> sh <= x < STK[1] >> sh}
if __name__ == '__main__':
    S = load(A[0], int(A[1], 16)); site = int(A[2], 16); k = [i for i, x in enumerate(S) if x[0] == site][-1]; RT, WT = rset(S[k][2]), wset(S[k][3]); LOW = 0xd0050000 if 'stack' not in O else 0; F = lambda s: {x for x in s if not (LOW and 0xd0000000 <= x < 0xd00506a8 + 0 and x < SP) and not any(a <= x < b for a, b in JUNK)}; SP = 0xd00506a8; print('%s step %x %x reads %d pieces, changes %d bytes' % (A[0], S[k][0], S[k][1], len(RT), len(WT)))
    for i in (range(k + 1, len(S)) if 'after' in O else range(k - 1, -1, -1)):
        R, W = rset(S[i][2]), wset(S[i][3]); W16 = {x >> 4 for x in W}; a = F({x for x in W if x >> 4 in RT}); b = F({x for x in WT if x >> 4 in R}); c = F(W & WT)
        if a or b or c or 'all' in O: print('%6x -> %6x  R %5d W %6d | %s%s%s' % (S[i][0], S[i][1], len(R), len(W), 'WRITES what it reads: %s  ' % show(a) if a else '', 'READS what it writes: %s  ' % show(b) if b else '', 'BOTH WRITE: %s' % show(c) if c else ''))
