# offline test of chiptest.py with a stand-in for the console: every set once, all words must be back at the end
import sys, re, random, struct; sys.path.insert(0, '@BO3@/build/wf2/mem'); import chiptest as S
E = open('@BO3@/build/bo3zm19s.elf', 'rb').read(0xdc0000); state = {}; REP, BASE = 0x39d00000, 7808; pic = [0]
def rd(a): return state[a] if a in state else struct.unpack_from('>I', E, a - 0x10000)[0] if a < 0xdd0000 else 0
def send(f, text, *a):
    o = []; assert len(text) < 4000, len(text)
    for c in [x.strip() for x in text.split(';')]:
        w = c.split(); assert len(c) < 250, len(c)
        if rd(S.HOOK) == 0x48979ec5: state[S.PAR + 8] = rd(S.PAR + 8) + 1
        if rd(S.PAR) == 1 and rd(S.HOOK) == 0x48979ec5: state[S.PAR] = 0; state[S.PAR + 4] = 0
        if w[0] == 'gpu': o.append('gpu on  48 steps, base %d reports %08x calls 5' % (BASE, REP) if w[1] == '1' else 'gpu off')
        elif w[0] == 'code': a = int(w[1], 16); assert len(w) - 2 <= 32; state.update({a + 4 * i: int(v, 16) for i, v in enumerate(w[2:])}); o.append('code ok')
        elif w[0] == 'w32': state[int(w[1], 16)] = int(w[2], 16); o.append('w32 ok')
        elif w[0] == 'mark': o.append('mark v n=1 t=2')
        elif w[0] == 'r32':
            a, n = int(w[1], 16), int(w[2], 16); r = []
            for q in range(n):
                x = a + 4 * q
                if REP <= x < REP + 16 * 8192:
                    idx = (x - REP) // 16 - BASE; s, k, e = idx // 96, idx % 96 // 2, idx % 2; t = 10**12 + s * 20000000 + k * 400000 + e * (100000 + k * 1000 + (30000 if k == 45 and rd(S.PAR + 20) == 0x90200000 else 0)); r.append((t >> 32, t & 0xffffffff, 7, 0)[(x >> 2) & 3])
                else: r.append(rd(x))
            o.append('%08x: ' % a + ' '.join('%08x' % v for v in r))
        elif w[0] == 'where': o.append('client 018c42e8 pos 856')
        elif w[0] in ('wait', 'pad'): pass
        else: raise SystemExit('unknown command ' + c)
    r = '\n'.join(o) + '\ndone 9 t=1ms'; assert len(r) < 12000, len(r); return r
import types, runpy
def mod(n, **k): m = types.ModuleType(n); m.__dict__.update(k); sys.modules[n] = m
class F:
    def quit(s): pass
old = send
def send(f, text, *a): return old(f, re.sub(r'(w32 1234560 1f4; )?tp [^;]*; ', '', text).replace('tp 857 -5331 128 0 0; ', ''), *a) if 'tp ' in text else old(f, text, *a)
mod('remote', send=send); mod('ps3', ftp=lambda: F(), T='/dev_hdd0/tmp/', get=None); mod('crowd', total=lambda: 0x1234560)
sys.argv = ['chiptest.py', '0', '2', 'reg', 'regs', 'packer', 'klar', 'bank']; runpy.run_path('@BO3@/build/wf2/mem/chiptest.py', run_name='__main__')
bad = {hex(a): hex(v) for a, v in state.items() if a < 0xdd0000 and not S.AT <= a < S.AT + 0x200 and struct.unpack_from('>I', E, a - 0x10000)[0] != v or S.PAR <= a < S.PAR + 40 and v}
print('words that are not back:', bad or 'none')
