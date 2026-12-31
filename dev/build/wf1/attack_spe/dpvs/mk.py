"""mk.py out-name [flags]: (attack_spe, from the author's mk.py) builds the program r_dpvs_static with the new culling.  far = for tests: code at 27000 behind everything, near = final place 4310..5697 (and rest)"""
import sys, subprocess, struct, re
D = '@BO3@/build/wf1/attack_spe/'; B = '@SDK@/cell/host-win32/spu/bin/spu-lv2-'
def run(*a):
    r = subprocess.run(a, capture_output=True, text=True); assert r.returncode == 0, r.stdout[-3000:] + r.stderr[-3000:]
    if r.stderr.strip(): print(r.stderr[:2000])
    return r.stdout
def build(src, flags, out, parts, entry='cull_cell', defs=()):
    """parts: [(address, sections)]; answer: [(address, bytes)], symbols"""
    run(B + 'gcc.exe', '-c', *flags, '-ffunction-sections', '-fno-builtin', '-fno-strict-aliasing', '-Wall', *defs, '-o', D + 'dpvs/%s.o' % out, src)
    open(D + 'dpvs/%s.ld' % out, 'w', newline='\n').write('SECTIONS {\n' + ''.join(' . = %#x; .part%d : { %s . = ALIGN(16); }\n' % (a, i, x) for i, (a, x) in enumerate(parts)) + ' /DISCARD/ : { *(.comment) *(.note*) }\n}\n')
    run(B + 'ld.exe', '-e', entry, '-T', D + 'dpvs/%s.ld' % out, '-o', D + 'dpvs/%s.elf' % out, D + 'dpvs/%s.o' % out); r = []
    for i, (a, x) in enumerate(parts): run(B + 'objcopy.exe', '-O', 'binary', '-j', '.part%d' % i, D + 'dpvs/%s.elf' % out, D + 'dpvs/%s.code' % out); r.append((a, open(D + 'dpvs/%s.code' % out, 'rb').read()))
    n = sum(int(l.split()[2], 16) for l in run(B + 'objdump.exe', '-h', D + 'dpvs/%s.elf' % out).splitlines() if len(l.split()) > 5 and l.split()[0].isdigit()); assert n == sum(len(b) for a, b in r), 'something was not placed: %d of %d' % (sum(len(b) for a, b in r), n)
    return r, {l.split()[2]: int(l.split()[0], 16) for l in run(B + 'nm.exe', D + 'dpvs/%s.elf' % out).splitlines() if len(l.split()) == 3}
def brsl(a, to): return 0x33000000 | ((to - a >> 2) & 0xffff) << 7
LOW = '*(.text.leaf) *(.text.rows) *(.text.cull_cell) . = ALIGN(16); *(.low)'; HIGH = '*(.text.fetch) . = ALIGN(16); *(.high)'
if __name__ == '__main__':
    far = 'far' in sys.argv; sys.argv = [x for x in sys.argv if x != 'far']; at = 0x27000 if far else 0x4310      # far: only for tests, the code behind everything else
    kind = sys.argv[1]; flags = sys.argv[2:] or ['-O2']; p = bytearray(open(D + 'orig/old.bin', 'rb').read()); W = lambda a: struct.unpack_from('>I', p, a - 0x4000)[0]
    calls = [a for a in range(0x5698, 0x5b38, 4) if W(a) == brsl(a, 0x5458)]; assert len(calls) == 2, calls
    r, sym = build(D + 'dpvs/cull.c', flags, kind, [(at, LOW), (0x71a0, HIGH)]);      # 71a0..770f: four functions of the library that nothing in this program can reach (reach.py), so the program keeps its size and fits into its old place
    assert not any(x >> 32 for x in r[1][1]); print({'%x' % a: len(b) for a, b in r}, {k: '%x' % v for k, v in sym.items()}); assert (far or len(r[0][1]) <= 0x5698 - 0x4310) and len(r[1][1]) <= 0x7710 - 0x71a0, 'too long'
    p[0x310:0x1698] = bytes(0x5698 - 0x4310)
    for a, b in r: p += bytes(max(0, a - 0x4000 + len(b) - len(p))); p[a - 0x4000:a - 0x4000 + len(b)] = b
    for a in calls: struct.pack_into('>I', p, a - 0x4000, brsl(a, sym['cull_cell'])); assert (W(a) >> 7 & 0xffff) << 2 == (sym['cull_cell'] - a) & 0x3ffff
    assert W(0x577c) == 0x42000000 | 0x8480 << 7 | 5      # ila $5: the copy of the world block stays at 8480
    assert far or len(p) == 0x4430; open(D + 'dpvs/%s.bin' % kind, 'wb').write(p); print(kind, len(p), '%x' % len(p))
