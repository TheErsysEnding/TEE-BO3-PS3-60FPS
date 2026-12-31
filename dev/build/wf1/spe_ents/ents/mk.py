"""mk.py [flags]: builds the program r_sceneents_model with the new light code in the room of the replaced functions (same size as before)
out: ents/new.bin; prints the free room of every hole"""
import sys, subprocess, struct, re
D = '@BO3@/build/wf1/spe_ents/ents/'; B = '@SDK@/cell/host-win32/spu/bin/spu-lv2-'; OLD = '@BO3@/build/wf1/r2_waitdraw/spe/r_sceneents_model.bin'
HOLES = [(0x4af0, 0x4fa0), (0x68f0, 0x7d68), (0x8168, 0x8e78)]
ENTRY = {0x4c68: 'n_probe', 0x82b8: 'n_grid', 0x7698: 'n_pixels'}
KEEP = dict(old_consts=0x7ef0, old_lights=0x6188, old_default=0x7dc0, old_box=0x6690, old_eval168=0x67e0)
SECT = ['*(.text.a)', '*(.text.b) *(.text.low1) . = ALIGN(16); *(.rodata*) *(.data*)', '*(.text.c)']
def setdir(d):
    global D; D = d
def run(*a):
    r = subprocess.run(a, capture_output=True, text=True); assert r.returncode == 0, r.stdout[-3000:] + r.stderr[-3000:]
    if r.stderr.strip(): print(r.stderr[:3000])
    return r.stdout
def build(flags=('-O2',), src=(('hot.c', '-O2'), ('cold.c', '-Os')), out='new', holes=HOLES, sect=SECT, entry=ENTRY, keep=KEEP, old=OLD, cend=0xce30):
    ob = []
    for f, o in src: ob.append(D + out + '_' + f[:-2] + '.o'); run(B + 'gcc.exe', '-c', o, *flags, '-fno-builtin', '-fno-strict-aliasing', '-Wall', '-o', ob[-1], D + f)
    s = ''.join('%s = %#x;\n' % x for x in keep.items()) + 'SECTIONS {\n' + ''.join(' . = %#x; .part%d : { %s . = ALIGN(4); }\n' % (a, i, x) for i, ((a, e), x) in enumerate(zip(holes, sect))) + ' /DISCARD/ : { *(.comment) *(.note*) }\n}\n'
    open(D + out + '.ld', 'w', newline='\n').write(s); run(B + 'ld.exe', '-e', list(entry.values())[0], '-T', D + out + '.ld', '-o', D + out + '.elf', *ob)
    p = bytearray(open(old, 'rb').read()); n0 = len(p); sym = {l.split()[2]: int(l.split()[0], 16) for l in run(B + 'nm.exe', D + out + '.elf').splitlines() if len(l.split()) == 3}; tot = 0
    hd = run(B + 'objdump.exe', '-h', D + out + '.elf'); n = sum(int(l.split()[2], 16) for l in hd.splitlines() if len(l.split()) > 5 and l.split()[0].isdigit())
    code = []
    for i, (a, e) in enumerate(holes):
        run(B + 'objcopy.exe', '-O', 'binary', '-j', '.part%d' % i, D + out + '.elf', D + out + '.code'); b = open(D + out + '.code', 'rb').read(); tot += len(b); va = next(int(l.split()[3], 16) for l in hd.splitlines() if len(l.split()) > 5 and l.split()[1] == '.part%d' % i); assert a <= va < a + 16; b = bytes(va - a) + b;       # the linker may start the part later (alignment)
        print('hole %x..%x: %d of %d bytes%s' % (a, e, len(b), e - a, '   TOO LONG by %d' % (len(b) - e + a) if len(b) > e - a else '')); code.append(b)
    assert tot == n, 'something was not placed: %d of %d\n%s' % (tot, n, hd)
    if any(len(b) > e - a for (a, e), b in zip(holes, code)): sys.exit('does not fit')
    inh = lambda x: any(a <= x < e for a, e in holes)
    for a in range(0x4000, 0x4000 + n0, 4):                                    # old code outside the holes: branches and hints to the replaced functions
        if inh(a): continue
        w = struct.unpack_from('>I', p, a - 0x4000)[0]; op = w >> 23
        if op in (0x40, 0x42, 0x44, 0x46, 0x64, 0x66): t = a + 4 * ((w >> 7 & 0xffff) - (0x10000 if w >> 22 & 1 else 0)); f = 7       # brz brnz brhz brhnz br brsl
        elif w >> 25 == 0x09: ro = (w & 127) | (w >> 23 & 3) << 7; t = a + 4 * ((w >> 7 & 0xffff) - (0x10000 if w >> 22 & 1 else 0)); f = 7      # hbrr
        else: continue
        t &= 0x3ffff
        if a >= cend: continue                                                # constants
        if t in entry: struct.pack_into('>I', p, a - 0x4000, (w & ~(0xffff << 7)) | ((sym[entry[t]] - a >> 2) & 0xffff) << 7)
        elif inh(t): print('REFERENCE into a hole at %x -> %x (%08x)' % (a, t, w)); assert w >> 25 == 0x09, 'branch into a hole'
    for (a, e), b in zip(holes, code): p[a - 0x4000:e - 0x4000] = bytes(e - a); p[a - 0x4000:a - 0x4000 + len(b)] = b
    assert len(p) == n0; open(D + out + '.bin', 'wb').write(p); return sym
if __name__ == '__main__':
    sym = build(tuple(sys.argv[1:])); print({k: '%x' % v for k, v in sorted(sym.items(), key=lambda x: x[1])})
