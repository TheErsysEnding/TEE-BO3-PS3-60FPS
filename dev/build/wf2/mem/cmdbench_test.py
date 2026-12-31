"""offline run of cmdbench.run() with a stand-in for the console: memory as a dictionary, the chip as a small time model that reads the list really word by word"""
import sys, struct, re; sys.path.insert(0, '@BO3@/build/wf2/mem'); import cmdbench as B
if 'feed' in sys.argv: B.tests_feed()
if 'jump' in sys.argv: B.tests_jump()
if 'fifo' in sys.argv: B.tests_fifo()
M = {B.WORD: B.HOME}; REP = 0x39d00000; rd = lambda a: M.get(a, 0); calls = []
def wr(a, b):
    for i in range(0, len(b), 4): M[a + i] = struct.unpack_from('>I', b, i)[0]
def chip():
    """runs the list like the front end of the chip: 2 ns per word, 100 ns per draw + 2 per index"""
    a = B.IO + rd(B.WORD); t = 10**12; dma = 0xbad68000; n = 0
    if rd(B.WORD) == B.HOME: return
    while True:
        w = rd(a); n += 1; assert n < 400000
        if w >> 29 == 1:
            z = B.IO + (w & 0x1ffffffc)
            if z == B.IO + B.HOME: return
            a = z; t += 20; continue
        assert not w & 3 and w != 0x20000, 'call or return in the own list %x' % w
        c = w >> 18 & 0x7ff; me = w & 0xfffc; V = [rd(a + 4 + 4 * i) for i in range(c)]; t += 2 * (c + 1)
        if me == 0x1a8: dma = V[0]
        if me == 0x1824: t += 100 + 2 * sum((v >> 24) + 1 for v in V)
        if me == 0x1800:
            num = (V[0] & 0xffffff) >> 4
            if dma == 0xbad68000: x = REP + 16 * num; M[x], M[x + 4], M[x + 8] = t >> 32, t & 0xffffffff, 5; assert B.STAMP <= num < 8192
            elif dma == 0xfeed0000: assert 0xc9000 <= num < 0xca000; x = 0xc0000000 + 16 * num; M[x], M[x + 4], M[x + 8] = t >> 32, t & 0xffffffff, 5
            else: assert dma == 0x66626660 and num < 2048
        a += 4 + 4 * c
def send(f, text, *a):
    o = []; chip(); assert len(text) < 4000
    for c in [x.strip() for x in text.split(';')]:
        w = c.split(); assert len(c) < 256, len(c)
        if w[0] == 'gpu': o.append('gpu on  48 steps, base %d reports %08x calls 5' % (B.STAMP, REP) if w[1] == '1' else 'gpu off')
        elif w[0] == 'code': wr(int(w[1], 16), b''.join(struct.pack('>I', int(x, 16)) for x in w[2:])); assert len(w) - 2 <= 32
        elif w[0] == 'w32': M[int(w[1], 16)] = int(w[2], 16); o.append('w32 ok')
        elif w[0] == 'r32': x, n = int(w[1], 16), int(w[2], 16); o.append('%08x: ' % x + ' '.join('%08x' % rd(x + 4 * i) for i in range(n)))
        elif w[0] == 'mcall':
            v = [int(x, 16) for x in w[1:]]; calls.append(v)
            if v[0] == B.AT:
                for i in range(0, v[3], 4): M[v[1] + i] = rd(v[2] + i)
            elif v[0] == B.AT + 0x40:
                for i in range(0, v[2], 4): M.pop(v[1] + i, None)
            else: raise SystemExit('call of %x' % v[0])
            o.append('call -> 0')
        elif w[0] in ('wait', 'pad', 'where', 'tp'): o.append('where ok') if w[0] == 'where' else None
        else: raise SystemExit('unknown command ' + c)
    r = '\n'.join(o) + '\ndone 9 t=1ms'; assert len(r) < 12200, len(r); return r
def load(f, L): [wr(a, b) for a, b in L]; return 'load ok 0 bad'
if 'main' in sys.argv:           # the whole program as the lead starts it, with stand-ins for every module that could reach the console
    import types, runpy
    def mod(n, **k): m = types.ModuleType(n); m.__dict__.update(k); sys.modules[n] = m
    class F:
        def quit(s): print('ftp closed')
    mod('remote', send=send); mod('ps3', ftp=lambda: F(), T='/dev_hdd0/tmp/', get=None); mod('ldfile', load=load); mod('crowd', total=lambda: 0x1234560); sys.argv = ['cmdbench.py', '3', '0', '500']; runpy.run_path('@BO3@/build/wf2/mem/cmdbench.py', run_name='__main__')
else:
    res = B.run(send, None, load, 3, 0, freeze=False); B.table(res, 500)
left = {a for a in M if a not in range(B.AT, B.AT + 0x80) and M[a] and a != B.WORD and a != 0x1234560}; print('memory left behind:', len(left), ' word', hex(M[B.WORD]))
