"""Timing variants of the two main figure programs for the running match (needs plain w32 only)
vppoke.py make  -> build/vpsw.json with switchable words and the blocks for the scratch memory; vppoke.py send -> writes the blocks and reads them back"""
import sys, json, struct, time; sys.path.insert(0, '@BO3@/src')
from vpopt import *
SCR = 0x32a00000; IO = 0x30000000; J = '@BO3@/build/vpsw.json'; MAIN = [0x33138830, 0x33139d30]
def insaddr(raw, a0, k):
    """address of instruction k inside a block"""
    n = len(raw) // 4; R = struct.unpack('>%dI' % n, raw); i = 0; L = []
    while R[i] != 0x20000:
        c = R[i] >> 18 & 0x7ff; me = R[i] & 0xfffc
        if 0xb80 <= me < 0xc00: L += [a0 + 4 * (i + 1 + j) for j in range(c)]
        i += 1 + c
    return L[4 * k:4 * k + 4]
def make():
    P = load(); S = {'vh': [], 'v1h': [], 'v1': [], 'txl2': []}; B = {}; a = SCR
    for p0 in MAIN:
        q = P[p0]; I = ins(q[0]); k = [i for i, t in enumerate(I) if 'HPOS' in t[0]][0]; new = asm(re.sub(r'^\w+ HPOS, .*', 'MOV HPOS, c[467].y', I[k][0]), I[k][1])
        for ad, w, o in zip(insaddr(q[3], p0, k), new, q[0][k]): S['vh'].append(['%x' % ad, '%x' % w, '%x' % o])
        for i, t in enumerate(I):
            if t[0].startswith('TXL'): ad = insaddr(q[3], p0, i)[1]; v = q[0][i][1]; S['txl2'].append(['%x' % ad, '%x' % (v & ~(31 << 22) | 1 << 22), '%x' % v])
        O, M = level1(q[0], q[1])
        for name, X_ in (('v1h', collapse(O)), ('v1', O)):
            W = block(words(X_), q[3]); B['%x' % a] = W; S[name].append(['%x' % p0, '%x' % (0x20000000 | a - IO), '81e9c']); a = a + 4 * len(W) + 127 & ~127
    json.dump({'sw': S, 'blocks': B}, open(J, 'w')); print({k: len(v) for k, v in S.items()}, {k: len(v) for k, v in B.items()})
def send_blocks():
    from remote import send; from ps3 import ftp, get, T
    B = json.load(open(J))['blocks']; L = ['w32 %x %x' % (int(a, 16) + 4 * i, w) for a, W in B.items() for i, w in enumerate(W) if w]; f = ftp()
    for i in range(0, len(L), 180): r = send(f, '\n'.join(L[i:i + 180]), 30, 1.5); print(i, r.count('w32 ok'), end=' ', flush=True)
    a0 = min(int(a, 16) for a in B); n = max(int(a, 16) + 4 * len(W) for a, W in B.items()) - a0; print(send(f, 'dump %x %x' % (a0, n), 30, 1.5).strip().splitlines()[-1]); time.sleep(1); d = get(f, T + 'tee_dump.bin'); f.quit()
    print({a: all(struct.unpack_from('>I', d, int(a, 16) - a0 + 4 * i)[0] == w for i, w in enumerate(W)) for a, W in B.items()})
if __name__ == '__main__': make() if sys.argv[1] == 'make' else send_blocks()
