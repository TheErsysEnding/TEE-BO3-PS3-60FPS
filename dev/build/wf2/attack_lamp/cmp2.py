"""cmp2.py: the finished lamp lists of r20 and fire (made on the PC by the job of the game) command by command: which words are different although the lamps show the same?"""
import collections
def cmds(f):
    W = [tuple(int(x, 16) for x in l.split()) for l in open(f)]; i = 0; out = []
    while i < len(W):
        a, w = W[i]; i += 1
        if (w & 3) == 2: out.append(('call', a, [w])); continue
        if w == 0: out.append(('nop', a, [0])); continue
        n = w >> 18 & 0x7ff; out.append(('%x' % (w & 0xfffc), a, [w] + [x[1] for x in W[i:i + n]])); i += n
    return out
if __name__ == '__main__':
    for L in (25, 26, 27, 28):
        A, B = (cmds('dep/walk_%s_%d.txt' % (s, L)) for s in ('r20', 'fire')); print('list', L, len(A), len(B), 'commands, the same order of methods', [x[0] for x in A] == [x[0] for x in B]); C = collections.Counter(); ex = {}
        for x, y in zip(A, B):
            if x[0] != y[0]: print('   order differs at %x / %x: %s %s' % (x[1], y[1], x[0], y[0])); break
            if x[2] != y[2]: k = x[0] if x[0] != '1efc' else '1efc c%d' % x[2][1]; C[k] += 1; ex.setdefault(k, []).append((x, y))
        for k, n in C.items():
            print('   %-12s %3d different' % (k, n))
            for x, y in ex[k][:3 if k in ('call', '1efc c376', '8e4', '1a00') else 1]: print('        %x: %s\n        %x: %s' % (x[1], ' '.join('%x' % v for v in x[2][:18]), y[1], ' '.join('%x' % v for v in y[2][:18])))
