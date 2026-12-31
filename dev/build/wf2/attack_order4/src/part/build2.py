"""build2.py [address of cull.bin (hex)]: builds the two changed job programs r_model_skin and r_draw_lit on top of version 19 (build/spe/new) -> out/*.bin + out/changes.json
Every replaced word of the place is compared first; nothing else in the programs changes."""
import sys, os, struct, subprocess, json; sys.stdout.reconfigure(encoding='utf8', errors='replace')
S = '@SDK@/cell/host-win32/spu/bin/'; H = '@BO3@/build/wf2/attack_order4/src/part/'; B = '@BO3@/build/spe/new/'; N = H + 'out/'; os.makedirs(N, exist_ok=True)
CULLEA = int(sys.argv[1], 16) if len(sys.argv) > 1 and sys.argv[0].endswith('build2.py') else 0x32a14000
HEAD, TABLE, ROOM = 0x36fb00, 0x371b00, 0x379b00; assert TABLE - HEAD == 0x2000
sys.path.insert(0, '@BO3@/src/spu')
def run(*a):
    r = subprocess.run(a, capture_output=True, text=True)
    if r.returncode or r.stderr.strip(): print(r.stdout, r.stderr)
    assert not r.returncode, a
def elf(path):
    d = open(path, 'rb').read(); sh, = struct.unpack_from('>I', d, 32); n, sx = struct.unpack_from('>HH', d, 48); T = [struct.unpack_from('>10I', d, sh + 40 * i) for i in range(n)]
    nm = lambda t, o: d[t[4] + o:d.index(b'\0', t[4] + o)].decode(); X = {nm(T[sx], t[0]): t for t in T}; st = X['.symtab']; ss = T[st[6]]; t = X['.text']
    q = X.get('.more'); return t[3], d[t[4]:t[4] + t[5]], (q[3], d[q[4]:q[4] + q[5]]) if q else None, {nm(ss, a): v for a, v in (struct.unpack_from('>II', d, st[4] + 16 * i) for i in range(st[5] // 16))}
def br(d):
    O = {}
    for i in range(0, len(d) - 3, 4):
        w, = struct.unpack_from('>I', d, i); o9 = w >> 23
        if o9 in (0x64, 0x66, 0x42, 0x40, 0x46, 0x44): v = w >> 7 & 0xffff; O[i] = i + 4 * (v - (v >> 15 << 16)) & 0x3ffff
    return O
bl = lambda at, to: 0x33000000 | ((to - at >> 2) & 0xffff) << 7            # brsl $0
stqr3 = lambda at, to: 0x23800003 | ((to - at >> 2) & 0xffff) << 7         # stqr $3
def asm(n, src, base, V, more=0):
    o, e = N + n + '.o', N + n + '.x'; run(S + 'spu-lv2-gcc.exe', '-c', '-x', 'assembler-with-cpp', H + src, '-o', o)
    open(N + n + '.ld', 'w', newline='\n').write('SECTIONS { .text 0x%x : { *(.text) } .more 0x%x : { *(.more) } /DISCARD/ : { *(.note*) *(.comment*) } }\n' % (base, more or base + 0x8000))
    run(S + 'spu-lv2-ld.exe', '-T', N + n + '.ld', '-e', '0', *['--defsym=%s=0x%x' % (k, v) for k, v in V.items()], o, '-o', e); a, t, q, sy = elf(e); assert a == base and (not q or not more or q[0] == more), hex(a); return (t, q[1], sy) if more else (t, sy)
def build(cullea=CULLEA):
    cull = open('@BO3@/build/wf2/attack_order4/src/cull/cull.bin', 'rb').read(); assert len(cull) <= 0x3c00; cull += bytes(0x3c00 - len(cull));      # always the same size: the job program does not change when only cull.c changes
    R = {}; C = {}
    for n in ('r_model_skin', 'r_draw_lit'):
        org = open(B + n + '.bin', 'rb').read(); d = bytearray(org); W = lambda x: struct.unpack_from('>I', org, x)[0]; J = br(org); put = lambda x, v: struct.pack_into('>I', d, x, v)
        if n == 'r_model_skin':
            t, sy = asm(n, 'skin.S', 0x2200, dict(OUT=0x1a000, DMAPUT=0x2050, DMAGET=0x1680, NEXT=0x648, READWORD=0x25c0, CTX=0x15c50, CMD=0x15c00, ROOM=ROOM, CULL=0x1d000, CULLSIZE=len(cull), CULLWORD=0x48000000 + cullea - (0xbde180 + 0x2390), CULLADD=(0xbde180 + 0x2390 - 0x48000000) & 0xffffffff)); lo, hi = 0x21f0, 0x25c0; assert sy['cull_ea'] == 0x2390, hex(sy['cull_ea'])
            assert W(0xc04) >> 23 == 0x66 and J[0xc04] == 0x2200 and J[0xc34] >= 0x2200, 'not the program of version 19'
            put(0xc04, bl(0xc04, sy['skin_part'])); put(0xc34, bl(0xc34, sy['skin_put'])); base = 0x2200; ok = lambda k, v: k in (0xc04, 0xc34)
        else:
            t, q, sy = asm(n, 'draw.S', 0x15840, dict(DONE=0x15bd0, FLAG=0x15830, POOL=0x2f410, CMD=0x2f440, INDEX=0x11218, DRAW=0x15570, HEAD=HEAD, TABLE=TABLE), 0x1f9fc); lo, hi, base = 0x15840, 0x15bd0, 0x15840
            assert len(q) <= 0x4c and W(0x1f9d0) >> 24 == 0x40 or len(q) <= 0x4c, hex(len(q)); assert not [k for k, v in J.items() if 0x1f9d0 <= v < 0x1fa48 and not 0x1f9d0 <= k < 0x1fa48] and W(0x1f9cc) == 0x35000000 == W(0x1fa44), 'the function at 1f9d0 is not the one nobody calls'
            assert W(0x1a7e8) == bl(0x1a7e8, 0x15570) and [k for k, v in J.items() if v == 0x15570] == [0x1a7e8], 'other callers of 15570'; put(0x1a7e8, bl(0x1a7e8, sy['pre'])); d[0x1f9fc:0x1f9fc + len(q)] = q
            assert W(0x15bf0) == bl(0x15bf0, 0x11218) and W(0x15bd4) == bl(0x15bd4, 0x12fd0) and W(0x132c) >> 23 == 0x24 and J[0x1328] == 0x2c8 and W(0x1584c) >> 23 == 0x24, 'not the program of version 19: %x %x %x' % (W(0x132c), W(0x15bf0), W(0x1584c))
            assert all(v in (0x1584c, 0x15bd0) for k, v in J.items() if (lo <= v < hi) != (lo <= k < hi) and (lo <= v < hi)), [(hex(k), hex(v)) for k, v in J.items() if lo <= v < hi and not lo <= k < hi]; assert sy['draw14'] == 0x1584c
            put(0x15bf0, bl(0x15bf0, sy['hook'])); put(0x132c, stqr3(0x132c, sy['view'])); ok = lambda k, v: v == 0x1584c
        bad = [(hex(k), hex(v)) for k, v in J.items() if lo < v < hi and not lo <= k < hi and not ok(k, v)]; assert not bad, bad
        end = base + len(t); assert lo <= base and end <= hi, (n, 'too long', hex(end), hex(hi)); d[base:end] = t
        for k in range(end, hi, 4): put(k, 0x40200000)
        C[n] = [[k, W(k), struct.unpack_from('>I', d, k)[0]] for k in range(0, len(d) // 4 * 4, 4) if d[k:k + 4] != org[k:k + 4]]; open(N + n + '.bin', 'wb').write(d); R[n] = bytes(d)
        print('%-13s new code %x..%x, room up to %x, %d words changed against version 19' % (n, base, end, hi, len(C[n])), {k: hex(v) for k, v in sy.items() if k in ('skin_put', 'draw14', 'hook', 'view')})
        open(N + n + '.txt', 'w', newline='\n').write(subprocess.run([S + 'spu-lv2-objdump.exe', '-b', 'binary', '-m', 'spu', '-EB', '-D', N + n + '.bin'], capture_output=True, text=True).stdout)
    json.dump(C, open(N + 'changes.json', 'w', newline='\n')); R['cull'] = cull; return R
if __name__ == '__main__': build()
