"""partpic.py live.json snap [variant]: whole picture of the main thread (physics jobs really run) without and with a live part: all memory equal?  Afterwards the cost model for the physics alone"""
import sys, json, re; from pic import *
def places(cfg, var='1'):
    J = json.load(open(cfg)); D = os.path.dirname(cfg).replace(os.sep, '/') + '/'; at = int(J['at'], 16); L = []; sym = {}
    for n, p in J['parts'].items():
        b = open(D + n + '.bin', 'rb').read(); L.append((at, b)); e = open(D + n + '.elf', 'rb').read(); shoff = struct.unpack_from('>Q', e, 40)[0]; shn = struct.unpack_from('>H', e, 60)[0]; S = [struct.unpack_from('>2I4Q2I2Q', e, shoff + 64 * i) for i in range(shn)]
        for s in S:
            if s[1] == 2:
                st = S[s[6]]
                for i in range(s[5] // 24):
                    nm, info, oth, shx, val, sz = struct.unpack_from('>IBBHQQ', e, s[4] + 24 * i); q = e[st[4] + nm:e.index(b'\0', st[4] + nm)].decode(); sym[q] = val
        at = at + (len(b) + 127 & ~127) if False else at + len(b) + (-len(b) % 128)
    W = []
    for n in J['variants'][var]:
        for a, o, w in J['parts'][n]['places']:
            a = int(a, 16)
            if re.fullmatch('[0-9a-f]{8}', w): v = int(w, 16)
            else: op, t = w.split(); t = sym[t] if t in sym else int(t.lstrip('a'), 16); v = 0x48000000 | (t - a) & 0x3fffffc | (op == 'bl')
            W.append((a, int(o, 16), v))
    return L, W, sym
def load(m, cfg, var='1'):
    L, W, sym = places(cfg, var)
    for a, b in L: m.map(a, len(b)); m.write(a, b)
    for a, o, v in W: assert m.r32(a) == o, '%x %08x' % (a, m.r32(a)); m.w32(a, v)
    m.keep(); return sym
if __name__ == '__main__':
    cfg, s = sys.argv[1:3]; var = sys.argv[3] if len(sys.argv) > 3 else '1'; a = pic(s); ra = go(a); A = mem(a); print(s, 'old', a.where(ra)[:90], ra.n)
    b = pic(s); load(b, cfg, var); rb = go(b); B = mem(b); print(s, 'new', b.where(rb)[:90], rb.n); L, W, sym = places(cfg, var); own = {x + i for x, c in L for i in range(len(c))} | {x + i for x, o, v in W for i in range(4)}
    n, g = diff(a, A, b, {k: v for k, v in B.items() if k not in own}); print('different bytes', n, g[:20]); a.close(); b.close()
