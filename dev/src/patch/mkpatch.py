"""The patcher itself: mkpatch.py in.elf out.elf [fig,main,...]   Works on the decrypted program of the owner's game (BLES02166 1.07, zombies), brings no game files.
Every place is compared with a checksum or the expected instruction first; anything else stops the patch."""
import sys, os, struct, subprocess, json, re, hashlib; H = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/') + '/'; sys.path[:0] = [H, H + '..', H + '../spu']; sys.stdout.reconfigure(encoding='utf8', errors='replace')
BIN = '@SDK@/cell/host-win32/ppu/bin/ppu-lv2-'; B = '@BO3@/build/patch/'; os.makedirs(B, exist_ok=True); ROOM, FULL = 0x379b00, 0x3c0000
bl = lambda a, t, link=1: 0x48000000 | (t - a) & 0x3fffffc | link
def run(*a):
    r = subprocess.run(a, capture_output=True, text=True)
    if r.returncode: sys.exit(' '.join(a) + '\n' + r.stdout[:3000] + r.stderr[:3000])
    if r.stderr.strip(): print(r.stderr[:1500])
    return r.stdout
def template():
    """the new bone part with place holders: registers 50.. = rows a b c, position, four free ones; constants 500.. = 3, 1, .5, 0, row places"""
    from vpasm import asm; from vpopt import brb, bri, X; a, b, c, r, q, u, v, w = range(50, 58); one = 'MOV R%d.w, c[501].x' % r; O = ['MUL R%d, v.t7, c[500].x' % r, 'ARL A0, R%d' % r]
    for n, y in enumerate(X):
        for row, reg in ((0, a), (1, b), (2, c)): O.append(('MUL R%d, v.t6.%s, c[A0.%s+%d]' % (reg, y, y, row)) if not n else 'MAD R%d, v.t6.%s, c[A0.%s+%d], R%d' % (reg, y, y, row, reg))
    O.append(one); n1 = len(O); O += ['ADD R%d, R%d, c[502].x' % (r, r), 'MOV R%d.w, c[503].x' % q]
    for n, y in enumerate(X):
        O += ['MAD R%d.xyz, R%d.%s, c[504].x, c[504].xyzz' % (q, r, y), 'TXL R%d, R%d.xxxw' % (u, q), 'TXL R%d, R%d.yyyw' % (v, q), 'TXL R%d, R%d.zzzw' % (w, q)]
        O += [('MUL R%d, v.t6.%s, R%d' % (d, y, e)) if not n else 'MAD R%d, v.t6.%s, R%d, R%d' % (d, y, e, d) for d, e in ((a, u), (b, v), (c, w))]
    O.append(one); n2 = len(O); W = [asm(t) for t in O]; W[0] = brb(W[0], 1, 0, n1); W[n1 - 1] = bri(W[n1 - 1], n2); assert n2 == 46; return [x for t in W for x in t]
def headhash(p, C):
    """number of a bone part: registers counted in the order they appear, constants with their values (same as in vpconv.c)"""
    h = 0x811c9dc5; ids = {}; N = lambda r: ids.setdefault(r, len(ids))
    for d0, d1, d2, d3 in p[:99]:
        s = [(d1 & 0xff) << 9 | d2 >> 23, d2 >> 6 & 0x1ffff, (d2 & 63) << 11 | d3 >> 21]; s = [x & ~0xfc | N(x >> 2 & 63) << 2 if x & 3 == 1 else x for x in s]; e0, e3 = d0, d3 & 0x1fffff; ci = d1 >> 12 & 1023; own = 0
        for k in range(3):
            if s[k] & 3 == 3 and 4 * ci in C and 4 * ci + 3 in C:
                for q in range(4): h = (h ^ C[4 * ci + (s[k] >> 14 - 2 * q & 3)]) * 0x01000193 & 0xffffffff
                s[k] &= ~0xff00; own = 1023 << 12
        if d0 >> 15 & 63 != 63 and d1 >> 22 & 31 != 13: e0 = d0 & ~(63 << 15) | N(d0 >> 15 & 63) << 15
        if d3 >> 7 & 63 != 63: e3 = e3 & ~(63 << 7) | N(d3 >> 7 & 63) << 7
        for e in (e0, d1 & ~(0xff | own) | s[0] >> 9, s[0] << 23 & 0xffffffff | s[1] << 6 | s[2] >> 11, e3 | s[2] << 21 & 0xffffffff): h = (h ^ e) * 0x01000193 & 0xffffffff
    return h
PREDSIZE = 32 + 11904 + 16 * 368                         # work in pred.c
def predwork(stat, parts): return (stat + 0x40 + (0x460 if 'main' in parts else 0) + 0x7f) & ~0x7f
def extwork(stat, parts): return (predwork(stat, parts) + (PREDSIZE if 'pred' in parts else 0) + 0x7f) & ~0x7f       # table of the lighting, 0x720 further on the time word of the sound part
EXTSIZE = 0x7e0; ASM = lambda name: open(H + name, encoding='utf8').read()
def cave(at, stat, parts, main_sw=0):
    """assembles all additions for address at; stat = 64 bytes of statistics + work memory behind the data of the game"""
    K = json.load(open(H + 'known.json')); s = open(H + 'hooks.S').read(); O = []
    s += ' .align 4\nvpknown: ' + ''.join(' .long %#x\n' % k for k in K + [0]) + ' .align 4\nvptpl:\n' + ''.join(' .long %s\n' % ','.join('%#x' % x for x in T) for T in [template()[i:i + 4] for i in range(0, 184, 4)])
    if 'main' in parts:                                                        # shorter ways of the main thread (caves.S), its work memory at stat + 0x40
        m = open(H + 'mainfix.S').read(); D = stat + 0x40; ha = (D + 0x8000) >> 16; lo = lambda k: '%d' % (D + k - (ha << 16)); old = {'ST': -0x1800, 'RES': -0x17fc, 'CL': -0x17f8, 'SW': -0x17f0, 'FILL': -0x17ec, 'BM': -0x17e0, 'BE': -0x15c0}
        m = re.sub(r' \.set DH,\S+', ' .set DH,%#x' % ha, m)
        for k, v in old.items(): m, n = re.subn(r' \.set %s,-0x[0-9a-f]+' % k, ' .set %s,%s' % (k, lo(v + 0x1800)), m); assert n == 1, k
        assert not (D + 0x20) & 15; s += '\n .align 4\n' + re.sub(r' \.globl _start\n_start:\n', '', m).replace(' .text\n', '')
    if 'pred' in parts: s += '\n .align 4\n' + re.sub(r' \.machine ppc64\n \.text\n \.globl _start\n_start:\n', '', open(H + 'pred.S').read())      # shorter player prediction
    open(B + 'cave.S', 'w', newline='\n').write(s); run(BIN + 'gcc.exe', '-c', '-x', 'assembler', *['-Wa,--defsym,%s=%#x' % t for t in (('STAT', stat), ('ROOM', ROOM), ('FULL', FULL))], B + 'cave.S', '-o', B + 'cave.o')
    run(BIN + 'gcc.exe', '-O2', '-fno-builtin', '-fno-jump-tables', '-mcpu=cell', '-Wall', '-c', H + 'vpconv.c', '-o', B + 'vpconv.o'); ob = [B + 'cave.o', B + 'vpconv.o']
    if 'pred' in parts: ob.append(B + 'pred.o'); run(BIN + 'gcc.exe', '-O2', '-fno-builtin', '-fno-strict-aliasing', '-fno-jump-tables', '-mcpu=cell', '-Wall', '-DWORK=%#x' % predwork(stat, parts), '-c', H + 'pred.c', '-o', B + 'pred.o')
    ext = extwork(stat, parts); X = []
    if 'light' in parts: X += [('light.S', re.sub(r' \.globl _start\n_start: nop\n', '', ASM('light.S'))), ('light_k.S', ASM('light_k.S'))]; ob.append(B + 'light.o'); run(BIN + 'gcc.exe', '-O2', '-fno-builtin', '-fno-strict-aliasing', '-fno-jump-tables', '-mcpu=cell', '-Wall', '-DLTAB=%#x' % ext, '-c', H + 'light.c', '-o', B + 'light.o')
    if 'cull' in parts: X.append(('cull.S', ASM('cull.S').replace('AHEAD', '512')))
    X += [(k + '.S', ASM(k + '.S')) for k in ('poly', 'snd', 'pre', 'room', 'scan', 'prio', 'poll', 'stat') if k in parts]
    for name, t in X: open(B + 'x_' + name, 'w', newline='\n').write(t); run(BIN + 'gcc.exe', '-c', '-x', 'assembler', *['-Wa,--defsym,%s=%#x' % t for t in (('SNDW', ext + 0x720), ('SCANW', ext + 0x724), ('SCANT', 100 * 79800), ('POLLW', ext + 0x740), ('POLLT', 100 * 79800))], B + 'x_' + name, '-o', B + 'x_' + name + '.o'); ob.append(B + 'x_' + name + '.o'); s += t
    T = {k: int(k[1:], 16) for k in set(re.findall(r'\ba([0-9a-f]{4,6})\b', s)) for k in ['a' + k]}; T.update(g_vpfix=0x4094f0, g_alloc=0x5895f0)
    run(BIN + 'ld.exe', '-m', 'elf64_lv2', '-nostdlib', '-e', '_start', '-Ttext', hex(at), *[x for k, v in T.items() for x in ('--defsym', '%s=%#x' % (k, v))], '-o', B + 'cave.elf', *ob); run(BIN + 'objcopy.exe', '-O', 'binary', '-j', '.text', B + 'cave.elf', B + 'cave.bin')
    for l in run(BIN + 'objdump.exe', '-h', B + 'cave.elf').splitlines(): q = l.split(); assert not (len(q) > 3 and q[0].isdigit() and q[1].split('.')[1] in ('toc', 'rodata', 'data', 'bss', 'got') and int(q[2], 16)), 'Konstanten ausserhalb des Codes: ' + l
    sym = {l.split()[2]: int(l.split()[0], 16) for l in run(BIN + 'nm.exe', B + 'cave.elf').splitlines() if len(l.split()) == 3}; c = open(B + 'cave.bin', 'rb').read(); assert sym['_start'] == at; return c + bytes(-len(c) % 4), sym
SHP, SHPTAB, SHPSUM = 0xbe8680, 512, '4b2a6fac4e5601ad3ee31e5a94d31e8e16e7d8c4'                              # the game's SPE job r_shaderpatch_ps3; entries of the table: shortening worth it or not
def fpo(ea, tab, minq=30, gain=40, regs=8):
    """shorter pixel programs (src/spe): code for the SPE (ea in main memory, table at tab) and the piece that calls it out of the job. regs: every program gets at least this many registers per pixel, fewer pixels in flight keep the texture cache warm"""
    d = 'build/spe/out'; o = '@BO3@/' + d + '/'; os.makedirs(o, exist_ok=True); r = subprocess.run(['wsl', '-e', 'sh', '@BO3_WSL@/src/spe/build.sh', '%x' % ea], capture_output=True, text=True, stdin=subprocess.DEVNULL, env=dict(os.environ, MSYS_NO_PATHCONV='1', OUT=d, WSLENV='OUT'))
    assert r.returncode == 0, r.stdout + r.stderr
    b = bytearray(open(o + 'fpo.bin', 'rb').read()); s = open(o + 'stub.bin', 'rb').read(); assert struct.unpack_from('>I', b)[0] == 0x2b0b3 and len(b) % 16 == 0 and len(s) % 4 == 0 and len(s) <= 0x7c; struct.pack_into('>8I', b, 0, 0x2b0b3, 1, minq, 0, tab, gain, regs, 1); return bytes(b), s
def patch(inp, out, parts):
    f = bytearray(open(inp, 'rb').read()); phoff, = struct.unpack_from('>Q', f, 32); ph = [list(struct.unpack_from('>IIQQQQQQ', f, phoff + 56 * i)) for i in range(2)]; p0, p1 = ph; o = lambda a: a - p0[3] + p0[2]; assert p0[3] == 0x10000 and p1[3] == 0xdd0000, 'anderes Programm'
    end = p0[3] + p0[5]; at = (end + 0x7f) & ~0x7f; stat = (p1[3] + p1[6] + 0x3f) & ~0x3f; size = 0x40 + (0x460 if 'main' in parts else 0); size = predwork(stat, parts) + PREDSIZE - stat if 'pred' in parts else size; size = extwork(stat, parts) + EXTSIZE - stat if {'light', 'snd', 'scan', 'poll'} & set(parts) else size; c, sym = cave(at, stat, parts)
    if 'fpo' in parts: tab = (stat + size + 0x7f) & ~0x7f; size = tab + SHPTAB - stat; c += bytes(-(at + len(c)) % 128); sym['fpo'] = at + len(c); sym['fpotab'] = tab; spe, stub = fpo(sym['fpo'], tab); c += spe
    lim = p1[3]; assert at + len(c) <= lim and p0[2] + (lim - p0[3]) <= p1[2] and not any(f[o(end):o(at) + len(c)]), 'kein Platz hinter dem Programm'; assert stat + size <= (p1[3] + p1[6] + 0xffff) & ~0xffff, 'kein Platz hinter den Daten'
    f[o(at):o(at) + len(c)] = c; n = 0
    def w(a, old, new):
        nonlocal n; x, = struct.unpack_from('>I', f, o(a)); assert x == old, '%x: %08x statt %08x' % (a, x, old); struct.pack_into('>I', f, o(a), new); n += 1
    if 'fig' in parts:
        w(0x58f934, 0x3c60003c, 0x3c600038); w(0x40fad0, 0x3ca001b8, 0x38630000 | ROOM & 0xffff); w(0x40fadc, 0x90c5e50c, 0x90c4e50c); assert 0x380000 + ((ROOM & 0xffff) - 0x10000) == ROOM   # limit of the command memory = ROOM
        w(0x40fe9c, 0x8067e508, 0x3c600000 | FULL >> 16)                         # but the whole size is still allocated
        w(0x40fea8, bl(0x40fea8, 0x5895f0), bl(0x40fea8, sym['hook_mem'])); w(0x1f34c0, bl(0x1f34c0, 0x4094f0), bl(0x1f34c0, sym['hook_vp']))
        for a, name in ((0xbde180, 'r_model_skin'), (0xb81e80, 'r_draw_lit'), (0xbc8280, 'r_draw_depth')):
            for k, old, new in json.load(open('@BO3@/build/spe/new/changes.json'))[name]: w(a + k, old, new)
    if 'main' in parts:
        for a, old, lab, link in MAIN: w(a, old, bl(a, sym[lab], link))
    if 'pred' in parts: w(0x119334, bl(0x119334, 0x73cdb8), bl(0x119334, sym['h_pmove'])); w(0x118e54, 0x386002e8, bl(0x118e54, sym['h_snap']))
    if 'light' in parts:                                                       # its constants are taken from the original code: must be these
        w(0x3d3414, bl(0x3d3414, 0x3d2c68), bl(0x3d3414, sym['.light']))
    if 'cull' in parts: w(0x985658, 0x38e00000, bl(0x985658, sym['cull_ball'], 0)); w(0x985580, 0xf821ffc1, bl(0x985580, sym['cull_box'], 0))
    if 'poly' in parts: w(0x3ebd38, 0xf821ffc1, bl(0x3ebd38, sym['poly_cull'], 0))
    if 'snd' in parts:
        k = extwork(stat, parts) + 0x720; hi, lo = (k + 0x8000) >> 16, k & 0xffff
        for a, old, new in ((0x5f520c, 0x63a70000, 0x3c600000 | hi), (0x5f5210, 0x3c80028c, 0x811e0020), (0x5f5214, 0x3c60028c, 0x91030000 | lo), (0x5f5218, 0x60e50000, bl(0x5f5218, 0x5f5250, 0)), (0x5f4ea0, 0x80830154, bl(0x5f4ea0, sym['snd_ask']))): w(a, old, new)
    if 'pre' in parts:
        for a, old, lab in PRE: w(a, old, bl(a, sym[lab], 0))
    if 'room' in parts: w(0x5f4288, 0xf821fef1, bl(0x5f4288, sym['snd_room'], 0))
    if 'scan' in parts:
        for a, old, lab in ((0x433828, 0x4324d8, 'tex_scan'), (0x433650, 0x431990, 'tex_done'), (0x4336b8, 0x431990, 'tex_done')): w(a, bl(a, old), bl(a, sym[lab]))
    if 'prio' in parts: w(0x1875c, 0x40820020, bl(0x1875c, sym['prio_b'], 0)); w(0x18528, bl(0x18528, 0xa3bcd4), bl(0x18528, sym['prio_a'])); w(0x19430, 0x3960008d, bl(0x19430, sym['nap'], 0))     # waiting for jobs
    if 'lock' in parts: w(0x6296b8, 0x2c05000a, 0x2c050000 | 200)                 # a lock is tried 200 times (some us) before the thread sleeps 50 us, not 10 times
    if 'poll' in parts: w(0x4ace7c, bl(0x4ace7c, 0xa3a354), bl(0x4ace7c, sym['np_status'])); w(0x58c8f4, bl(0x58c8f4, 0xa39c94), bl(0x58c8f4, sym['pad_info']))          # two system functions of every picture
    if 'stat' in parts: w(0x5ee854, 0x7f632e70, bl(0x5ee854, sym['stat_scan'], 0))                                                                                        # search for changed statistics after every hit
    if 'fpo' in parts:                                                         # shorter pixel programs: the call lies where the job reserves room in the ring, the piece itself on its text output (only used before a stop)
        g = lambda a: struct.unpack_from('>I', f, o(a))[0]; assert hashlib.sha1(bytes(f[o(SHP):o(SHP) + 32672])).hexdigest() == SHPSUM, 'anderes SPE-Programm'
        w(SHP + 0x470, g(SHP + 0x470), 0x40200000); w(SHP + 0xaa0, g(SHP + 0xaa0), 0x33000000 | (0x5900 - 0xaa0 >> 2) << 7)
        for k in range(0, len(stub), 4): w(SHP + 0x5900 + k, g(SHP + 0x5900 + k), struct.unpack_from('>I', stub, k)[0])
    for a, v in CONST:                                                         # numbers in the original code which the new functions read
        if struct.unpack_from('>I', f, o(a))[0] != v: sys.exit('Konstante bei %x' % a)
    if 'rsx' in parts:
        for a, old, new in RSX: w(a, old, new)
    struct.pack_into('>QQ', f, phoff + 32, at + len(c) - p0[3], at + len(c) - p0[3]); struct.pack_into('>Q', f, phoff + 56 + 40, stat + size - p1[3]); open(out, 'wb').write(f)
    print('%s: %d Woerter geaendert, %d Byte neu bei %x, Arbeitsspeicher %x..%x' % (os.path.basename(out), n, len(c), at, stat, stat + size)); json.dump({'cave': at, 'len': len(c), 'stat': stat, 'sym': sym, **({'pred': predwork(stat, parts)} if 'pred' in parts else {}), 'ext': extwork(stat, parts)}, open(os.path.splitext(out)[0] + '.patch.json', 'w')); return sym
MAIN = [(0x154938, 0xf821ff51, 'p1a', 0), (0x9c030, 0x807f0250, 'p1b', 0), (0xe4644, 0x4bffe80d, 'p1c', 1), (0xe5d20, 0xf821ff61, 'p4', 0), (0x1917c, 0x48a22cd9, 'p5', 1), (0x19338, 0x48a22b1d, 'p5', 1), (0x5f9988, 0x480249f1, 'p6', 1),
        (0x16f42c, 0x4bf62a45, 'arm', 1), (0x41e880, 0x481ffdc1, 'fill', 1), (0x41e8cc, 0x481ffd75, 'fill', 1), (0x41e8dc, 0x481ffd65, 'fill', 1), (0x1e3e04, 0x4835aaf5, 's1', 1), (0x1e3e28, 0x4835a08d, 's2', 1), (0x1e3e94, 0x48359ab5, 's3', 1),
        (0x16e7d0, 0x4bf76101, 'c1', 0), (0xe5970, 0x48538cd1, 'c2', 0), (0x16eaf4, 0x4bfaacd5, 'c3', 0)]
# Pixels hidden behind nearer ones: the graphics chip can reject them in blocks before they are shaded. The game sets the limits of this test (0x1ea8: forward, push back) to
# ffff/ffff for the lit picture, which switches it off in practice; 20/100 was the best pair measured (100/100 is the value the game itself sets at the start of a picture).
# With a working test it pays to draw the figures (LIT) before the walls (LIT_BSP): the arguments of the two calls of 3ce118 are exchanged. The picture stays the same.
RSX = [(0x3c81f4, 0x6084ffff, 0x60840020), (0x3c81f8, 0x60a5ffff, 0x60a50100),
       (0x3cedc0, 0x38c00011, 0x38c00013), (0x3cedcc, 0x62670000, 0x62870000), (0x3ceddc, 0x38a00000, 0x38a00002), (0x3cede0, 0x31298f54, 0x31298f74), (0x3cede8, 0x39000000, 0x39000002), (0x3cedec, 0x39400000, 0x39400002),
       (0x3cee2c, 0x38c00013, 0x38c00011), (0x3cee34, 0x39000002, 0x39000000), (0x3cee38, 0x31298f74, 0x31298f54), (0x3cee40, 0x39400002, 0x39400000), (0x3cee4c, 0x38a00002, 0x38a00000), (0x3cee54, 0x62870000, 0x62670000)]
# first instructions of the loops over the objects of the picture (pre.S)
PRE = [(0x16b90c, 0x80780024, 'l_16b'), (0x37754, 0x7c83e814, 'l_377'), (0x10c544, 0x38600000, 'l_10c'), (0x14e524, 0x7c78e014, 'l_14e'), (0x116d24, 0x3b600000, 'l_116'), (0xce878, 0x3c6000f3, 'l_ce8'), (0xd86a4, 0x3c6000f3, 'l_d86'), (0xd70ac, 0x3c6000f3, 'l_d70'), (0x14ffec, 0x334f2ea0, 'l_14f'), (0x152bf8, 0x3c6000f3, 'l_152'), (0xe4c28, 0x3c6000f3, 'l_e4c'), (0xe5b18, 0x3c8000f3, 'l_e5b'), (0x16ba6c, 0x7c001a2c, 'l_16c'), (0xe576c, 0x7c001a2c, 'l_e57'), (0x1c8b74, 0xa0630000, 'l_1c8'), (0x15364c, 0x7ca43814, 'l_153')]
CONST = [(0x5f4260, 0x3f800000), (0x5f4270, 0x00010203), (0x5f4280, 0xbc23d70a), (0x3d1c4c, 0xc1800000), (0x3d1c50, 0x42000000), (0x3d1c54, 0x37800080), (0x3d1c58, 0x40400000), (0x983f98, 0x42000000), (0x983f9c, 0x3d000000), (0x983fa0, 0x437f0000), (0x985650, 0x00000000), (0x3ebd30, 0x3e000000)]
if __name__ == '__main__': patch(sys.argv[1], sys.argv[2], sys.argv[3].split(',') if len(sys.argv) > 3 else ['fig', 'main', 'rsx', 'pred', 'light', 'cull', 'poly', 'snd', 'pre', 'room', 'scan', 'prio', 'poll', 'lock', 'stat', 'fpo'])
