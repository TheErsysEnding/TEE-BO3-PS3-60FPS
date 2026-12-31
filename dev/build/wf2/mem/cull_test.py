# offline test of cull.py: the whole program with stand-ins for every module that could reach the console
import sys, re, types, runpy, struct; sys.path[:0] = ['@BO3@/build/wf2/mem']; import stepts as S
M = {}; REP, BASE = 0x39d00000, 7808
def cyc():
    v = (M.get(0xbe91a4, 0) >> 7 & 0xffff) << 16 | M.get(0xbe91ac, 0) >> 7 & 0xffff; return {0x0dcdc001: 1, 0x0dcdc081: 65.64, 0x0dcdc501: 130.3}.get(v, 90)
def send(f, text, *a):
    o = []
    for c in [x.strip() for x in text.split(';')]:
        w = c.split(); assert len(c) < 250, len(c)
        if w[0] == 'gpu': o.append('gpu on  48 steps, base %d reports %08x calls 5' % (BASE, REP) if w[1] == '1' else 'gpu off')
        elif w[0] == 'code':
            x = int(w[1], 16)
            for i, v in enumerate(w[2:]): M[x + 4 * i] = int(v, 16)
            o.append('code %08x %d words, kernel 00000000' % (x, len(w) - 2))
        elif w[0] == 'mark': o.append('mark v n=1 t=2')
        elif w[0] == 'r32':
            x, n = int(w[1], 16), int(w[2], 16); r = []
            if x >= 0xc0000000: r = [M.get(x + 4 * i, 0) for i in range(n)]
            else:
                z = M.get(0xbb445c, 0x206); px = {0x200: 0, 0x206: 700000, 0x207: 3200000}[z]
                for q in range(n // 4):
                    idx = (x - REP) // 16 + q - BASE; s, k, e = idx // 96, idx % 96 // 2, idx % 2; t = 10 ** 12 + s * 90000000 + k * 1000000 + e * int(200000 + px * cyc() / 24 / 0.5); r += [t >> 32, t & 0xffffffff, 1000 * k + e * 450000, 0]
            o.append('%08x: ' % x + ' '.join('%08x' % v for v in r))
        elif w[0] == 'where': o.append('client 018c42e8 pos 856')
        elif w[0] in ('wait', 'pad', 'tp', 'w32'): pass
        else: raise SystemExit('unknown command ' + c)
    assert len(text) < 4000, len(text); r = '\n'.join(o) + '\ndone 9 t=1ms'; assert len(r) < 12000, len(r); return r
def load(f, B, secs=40):
    for a, b in B:
        for i in range(0, len(b), 4): M[a + i] = struct.unpack_from('>I', b, i)[0]
def mod(n, **k): m = types.ModuleType(n); m.__dict__.update(k); sys.modules[n] = m
class F:
    def quit(s): print('ftp closed')
mod('remote', send=send); mod('ps3', ftp=lambda: F(), T='/dev_hdd0/tmp/', get=None); mod('ldfile', load=load); mod('crowd', total=lambda: 0x1234560); sys.argv = ['cull.py', '0', '2']
runpy.run_path('@BO3@/build/wf2/mem/cull.py', run_name='__main__')
E = open(S.ELF, 'rb').read(0xe00000); assert all(v == (0 if a >= 0xc0000000 else struct.unpack_from('>I', E, a - 0x10000)[0]) for a, v in M.items()), 'not everything is back'; print('all', len(M), 'words are back')
