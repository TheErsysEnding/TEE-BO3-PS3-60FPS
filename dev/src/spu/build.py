"""Builds the three changed job programs: build.py -> build/spe/new/{r_model_skin,r_draw_lit,r_draw_depth}.bin + changes.json
The additions are assembled for their place in the program; every replaced word is compared with the original first."""
import sys, os, struct, subprocess, json, re; sys.stdout.reconfigure(encoding='utf8', errors='replace')
S = '@SDK@/cell/host-win32/spu/bin/'; H = '@BO3@/src/spu/'; B = '@BO3@/build/spe/'; N = B + 'new/'; os.makedirs(N, exist_ok=True)
ROOM = 0x379b00                                                       # place of the bone commands behind the command memory of a picture (was 0x3c0000 long)
P = {'r_model_skin': dict(src='mskin.S', base=0x2200, OUT=0x1a000, DMAPUT=0x2050, NEXT=0x648, READWORD=0x25c0, CTX=0x15c50, ROOM=ROOM),
     'r_draw_lit': dict(src='draw.S', base=0x156c0, BONES=0x156c0, DONE=0x1584c, BITS=0x15a00, POOL=0x2f410, DESC=0x2f2c0, TABLE=0x2f490, ROOM=ROOM, CALLOFF=ROOM + 8 + 2 - 0x30000000 & 0xffffffff),
     'r_draw_depth': dict(src='draw.S', base=0x10030, BONES=0x10038, DONE=0x101c4, BITS=0x10378, POOL=0x22b10, DESC=0x229c0, TABLE=0x22b90, ROOM=ROOM, CALLOFF=ROOM + 8 + 2 - 0x30000000 & 0xffffffff)}
def run(*a):
    r = subprocess.run(a, capture_output=True, text=True); 
    if r.returncode or r.stderr.strip(): print(r.stdout, r.stderr)
    assert not r.returncode, a
def elf(path):
    """sections and symbols of a linked file"""
    d = open(path, 'rb').read(); sh, = struct.unpack_from('>I', d, 32); n, sx = struct.unpack_from('>HH', d, 48); T = [struct.unpack_from('>10I', d, sh + 40 * i) for i in range(n)]
    nm = lambda t, o: d[t[4] + o:d.index(b'\0', t[4] + o)].decode(); X = {nm(T[sx], t[0]): t for t in T}; st = X['.symtab']; ss = T[st[6]]; t = X['.text']
    return t[3], d[t[4]:t[4] + t[5]], {nm(ss, a): v for a, v in (struct.unpack_from('>II', d, st[4] + 16 * i) for i in range(st[5] // 16))}
def br(d):
    """all direct branches of a program: place -> target"""
    O = {}
    for i in range(0, len(d) - 3, 4):
        w, = struct.unpack_from('>I', d, i); o9 = w >> 23
        if o9 in (0x64, 0x66, 0x42, 0x40, 0x46, 0x44): v = w >> 7 & 0xffff; O[i] = i + 4 * (v - (v >> 15 << 16)) & 0x3ffff
    return O
def bl(at, to): return 0x33000000 | ((to - at >> 2) & 0xffff) << 7
def build():
    C = {}
    for n, c in P.items():
        V = {k: v for k, v in c.items() if k not in ('src', 'base')}; o = N + n + '.o'; e = N + n + '.x'
        run(S + 'spu-lv2-gcc.exe', '-c', '-x', 'assembler-with-cpp', *['-D%s=0x%x' % (k, v) for k, v in V.items() if k in ('BONES', 'BITS')], H + c['src'], '-o', o)
        open(N + n + '.ld', 'w', newline='\n').write('SECTIONS { .text 0x%x : { *(.text) } /DISCARD/ : { *(.note*) *(.comment*) } }\n' % c['base'])
        run(S + 'spu-lv2-ld.exe', '-T', N + n + '.ld', '-e', '0', *['--defsym=%s=0x%x' % (k, v) for k, v in V.items() if k not in ('BONES', 'BITS')], o, '-o', e)
        a, t, sy = elf(e); assert a == c['base'], hex(a); d = bytearray(open(B + n + '.bin', 'rb').read()); org = bytes(d); J = br(org); W = lambda x: struct.unpack_from('>I', org, x)[0]
        def put(x, y, lo, hi):
            """copies new code [x, y) into the free range [lo, hi), the rest becomes empty instructions"""
            assert lo <= x and y <= hi, (n, hex(x), hex(y), hex(hi)); bad = [(hex(k), hex(v)) for k, v in J.items() if lo < v < hi and not lo <= k < hi]; assert not bad, bad
            d[x:y] = t[x - a:y - a]
            for k in range(y, hi, 4): struct.pack_into('>I', d, k, 0x40200000)
            print('%-13s %x..%x neu, Platz bis %x' % (n, x, y, hi))
        if n == 'r_model_skin':
            assert W(0xc04) == bl(0xc04, 0x648) and W(0xc34) == bl(0xc34, 0x2050) and W(0xc00) == 0x1c080083, 'Original anders %x' % W(0xc00)
            put(sy['skin_part'], a + len(t), 0x21f0, 0x25c0); struct.pack_into('>I', d, 0xc04, bl(0xc04, sy['skin_part'])); struct.pack_into('>I', d, 0xc34, bl(0xc34, sy['skin_put']))
        else:
            put(sy['bones'], sy['bones_end'], c['BONES'], c['DONE']); put(sy['bits'], sy['bits_end'], c['BITS'], c['BITS'] + 0x64)
        C[n] = [[k, W(k), struct.unpack_from('>I', d, k)[0]] for k in range(0, len(d) // 4 * 4, 4) if d[k:k + 4] != org[k:k + 4]]; open(N + n + '.bin', 'wb').write(d); print('   ', len(d), 'Byte,', len(C[n]), 'Woerter geaendert')
        c['sym'] = sy
    for n in P: open(N + n + '.txt', 'w', newline='\n').write(subprocess.run([S + 'spu-lv2-objdump.exe', '-b', 'binary', '-m', 'spu', '-EB', '-D', N + n + '.bin'], capture_output=True, text=True).stdout)   # text for emu.py
    json.dump(C, open(N + 'changes.json', 'w')); return C
if __name__ == '__main__': build()
