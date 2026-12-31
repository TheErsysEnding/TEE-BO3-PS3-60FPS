# offline test of stepts.py with a stand-in for the console
import sys, re, random; sys.path.insert(0, '@BO3@/build/wf2/mem'); import stepts as S
state = {}; REP, BASE = 0x39d00000, 7808
def send(f, text, *a):
    o = []
    for c in [x.strip() for x in text.split(';')]:
        w = c.split()
        assert len(c) < 250, len(c)
        if w[0] == 'gpu': o.append('gpu on  48 steps, base %d reports %08x calls 5' % (BASE, REP) if w[1] == '1' else 'gpu off')
        elif w[0] == 'code':
            a = int(w[1], 16)
            for i, v in enumerate(w[2:]): state[a + 4 * i] = int(v, 16)
            o.append('code %08x %d words, kernel 00000000' % (a, len(w) - 2))
        elif w[0] == 'mark': o.append('mark v n=1 t=2')
        elif w[0] == 'r32':
            a, n = int(w[1], 16), int(w[2], 16); r = []
            if a == 0xc2f41000: r = [0x1e7e7e00, 0xc8001c9d, 0xc8000001, 0xc8000001]
            else:
                for q in range(n // 4):
                    idx = (a - REP) // 16 + q - BASE; s, k, e = idx // 96, idx % 96 // 2, idx % 2; t = 10**12 + s * 20000000 + k * 400000 + e * (100000 + k * 1000 + (50000 if k == 15 and state.get(0xbaa230) != 0x60900017 else 0)) + random.randint(0, 300)
                    if s == 2: t = 0
                    r += [t >> 32, t & 0xffffffff, 7, 0]
            o.append('%08x: ' % a + ' '.join('%08x' % v for v in r))
        elif w[0] == 'where': o.append('client 018c42e8 pos 856')
        elif w[0] in ('wait', 'pad'): pass
        else: raise SystemExit('unknown command ' + c)
    assert len(text) < 4000, len(text); r = '\n'.join(o) + '\ndone 9 t=1ms'; assert len(r) < 12000, len(r); return r
for s in S.SETS: S.run(send, None, 0, 2, S.variants([s]), True, True)
S.run(send, None, 0, 2, S.variants(['normal=clip 0 0 0', 's12=clip 12 8 8']) if False else S.variants(['a=code baa230 60900017', 'b=code baa230 60908017']), True, True)
import struct; E = open(S.ELF, 'rb').read(0xe00000); assert all(struct.unpack_from('>I', E, a - 0x10000)[0] == v for a, v in state.items()), 'not everything is back'; print('all', len(state), 'words are back')
