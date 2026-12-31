"""Reads the game's settings in a running game: dvars.py read [names]   ->  build/dvars.json {name: [address of the value, type, value]}"""
import sys, re, json, struct; sys.path.insert(0, '@BO3@/src')      # types: 1 yes/no, 2 float, 6 number, 7 choice
J = '@BO3@/build/dvars.json'
def load(): return json.load(open(J))
def val(t, v): return struct.unpack('>f', struct.pack('>I', v))[0] if t == 2 else v >> 24 if t == 1 else v
def enc(t, x): return struct.unpack('>I', struct.pack('>f', float(x)))[0] if t == 2 else int(x) << 24 if t == 1 else int(x)
if __name__ == '__main__':
    _a = sys.argv; sys.argv = ['x']; import dvarslots as D; sys.argv = _a
    from remote import send; from ps3 import ftp; F = ftp()
    S = D.slots(); names = sys.argv[2:] or list(S)
    def words(cmds, n):
        t = send(F, '\n'.join(cmds), 20, 2); return {int(m[1], 16): [int(x, 16) for x in m[2].split()] for m in re.finditer(r'^([0-9a-f]{8}): ((?:[0-9a-f]{8} ?)+)', t, re.M)}
    P = words(['r32 %x 1' % S[n][0] for n in names], 1); Q = {n: P[S[n][0]][0] for n in names if S[n][0] in P}
    V = {}
    for i in range(0, len(names), 40): V.update(words(['r32 %x 8' % Q[n] for n in names[i:i+40] if Q.get(n)], 8))
    R = {}
    for n in names:
        w = V.get(Q.get(n))
        if not w: print('%-28s kein Wert (%s)' % (n, hex(Q.get(n, 0)))); continue
        t = w[1] >> 8 & 255; R[n] = [Q[n] + 8, t, w[2]]; print('%-28s Typ %d Wert %-10s  roh %s' % (n, t, val(t, w[2]) if t != 2 else '%.4g' % val(5, w[2]), ' '.join('%08x' % x for x in w)))
    F.quit()
    try: old = load()
    except OSError: old = {}
    old.update(R); json.dump(old, open(J, 'w'), indent=1)
