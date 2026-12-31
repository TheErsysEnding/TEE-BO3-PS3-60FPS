"""linecache.py: finds the memory functions of the common SPE library in any SPE program of the game and builds the memory of lines (linecache.S) into it.
  python linecache.py find <program | file.bin>           functions found, places that call them
  python linecache.py build cfg.json                       -> <out>/img.bin (whole changed program), ext.bin, words.json (changed words: local store address, old, new), prints the symbols
cfg.json: program (name as in src/spemods.py) or image (file, loaded at 4000) | out (folder) | ls (local store address of the extension, 16 byte border, 6000 bytes free, at most 128 KB away from every place) |
  tags (1 KB border when lines = 32; in general 32 * lines bytes on a border of their size) | data (2 * 128 * lines bytes on a border of half their size) | lines (32, 64 or 128) | ext_ea (main memory address of the extension) |
  boot (name of a function that nobody calls any more, gets the loader, 84 bytes; default get32b, which is the same as get32) |
  sites ("all" or list of return addresses of small reads) | not (list of return addresses that stay as they are) | const (return addresses that use the second bank, which survives locks) | blocks (return addresses of getblock through the lines)
Rules, limits and the proof that is needed: read the head of linecache.S."""
import sys, os, re, json, struct, subprocess
D = os.path.dirname(os.path.abspath(__file__)).replace(os.sep, '/') + '/'; EB = '@BO3@/input/EBOOT.elf'; BIN = '/usr/local/ps3dev/spu/bin/spu-'
lin = lambda p: re.sub(r'^([A-Za-z]):', lambda m: '/mnt/' + m[1].lower(), p.replace(os.sep, '/'))
sx = lambda v, n: v - (1 << n) if v >> n - 1 & 1 else v
def wsl(*a):
    r = subprocess.run(['wsl', '-e', *a], capture_output=True, text=True, stdin=subprocess.DEVNULL, env=dict(os.environ, MSYS_NO_PATHCONV='1'))
    if r.returncode: raise SystemExit(' '.join(a) + '\n' + r.stdout[-1500:] + r.stderr[-1500:])
    return r.stdout
def program(n):
    if os.path.exists(n): return open(n, 'rb').read()
    a, z = json.load(open(D + 'programs.json'))[n]; a = int(a, 16); E = open(EB, 'rb').read()
    for i in range(5):
        t, fl, o, v, p, fs, ms, al = struct.unpack_from('>2I6Q', E, struct.unpack_from('>Q', E, 32)[0] + 56 * i)
        if t == 1 and v <= a < v + fs: return E[o + a - v:o + a - v + z]
# ---- the functions of the library, as they stand in entity_offload_spu: name, address, bytes, kind, place of the hook
REF = [('get8', 0x1f518, 136), ('get16', 0x1f5a0, 160), ('get32b', 0x1f640, 152), ('get32', 0x1f6d8, 152), ('get64', 0x1f770, 152), ('put8', 0x1f350, 136, 'drop1', 0x1f36c), ('put16', 0x1f3d8, 160, 'drop1', 0x1f3f4), ('put32', 0x1f478, 160, 'drop1', 0x1f494),
       ('getblock', 0x1fb48, 464), ('putblock', 0x20048, 688, 'dropn', 0x2006c), ('putlist', 0x1fd18, 416, 'dropn', 0x1fd20), ('putodd', 0x1feb8, 400, 'dropn', 0x1febc), ('putfence', 0x202f8, 416, 'dropn', 0x202fc),
       ('getbig', 0x1f078, 416), ('getnowait', 0x1f808, 416), ('getbig2', 0x1f9a8, 416), ('atomic_add', 0x20958, 192, 'drop1', 0x20980), ('atomic_add_job', 0x218d8, 192, 'dropx', 0x21900), ('cas', 0x20ba8, 224, 'flush', 0x20bcc),
       ('atomic_a', 0x20498, 160, 'flush', 0x204c0), ('atomic_b', 0x205d8, 160, 'flush', 0x20600), ('atomic_c', 0x20678, 184, 'flush', 0x2069c), ('atomic_d', 0x20730, 184, 'flush', 0x20754), ('atomic_e', 0x207e8, 184, 'flush', 0x20810), ('atomic_f', 0x208a0, 184, 'flush', 0x208c8),
       ('atomic_g', 0x20a18, 216, 'flush', 0x20a40), ('atomic_h', 0x20af0, 184, 'flush', 0x20b18), ('reserve_a', 0x20c88, 104, 'flush', 0x20c9c), ('reserve_b', 0x20cf0, 104, 'flush', 0x20d04), ('store_cond_a', 0x20d58, 112, 'flush', 0x20d6c), ('store_cond_b', 0x1f2e0, 112, 'flush', 0x1f2f4),
       ('wait_value', 0x20538, 160), ('wait_ppe_jobs', 0x210f0, 216), ('jobword_get', 0x21580, 72), ('jobdata_move', 0x214c8, 184)]
def opname(w):
    """only what the comparison needs: which bits are addresses"""
    o9, o8, o7 = w >> 23, w >> 24, w >> 25
    if o9 in (0x64, 0x66, 0x60, 0x62, 0x40, 0x42, 0x44, 0x46): return 'rel', ~(0xffff << 7)            # br brsl bra brasl brz brnz brhz brhnz
    if o9 in (0x67, 0x47, 0x61, 0x41): return 'data', ~(0xffff << 7)                                 # lqr stqr lqa stqa
    if o7 in (0x08, 0x09): return 'hint', ~(0xffff << 7)                                             # hbra hbrr
    if o7 == 0x21: return 'ila', ~(0x3ffff << 7)
    return '', -1
def words(b): return struct.unpack('>%dI' % (len(b) // 4), b[:len(b) & ~3])
def mask(W, i0, n, base=0):
    r = []
    for i in range(n):
        w = W[i0 + i]; k, m = opname(w)
        if k in ('rel', 'hint') and w >> 23 not in (0x60, 0x62):
            t = i + sx(w >> 7 & 0xffff, 16)
            if 0 <= t < n: m = -1                                              # jumps inside of the function are part of the comparison
        r.append((w & m & 0xffffffff, k))
    return r
def find(img):
    R = words(program('entity_offload_spu')); W = words(img); F = {}
    for q in REF:
        n = q[2] // 4; i = (q[1] - 0x4000) // 4; m = mask(R, i, n); F[q[0]] = [0x4000 + 4 * j for j in range(0, len(W) - n) if W[j] == R[i] and mask(W, j, n) == m]
    if F['get32b'] == F['get32']: F['get32b'] = F['get32'][:1]; F['get32'] = F['get32'][1:2] or F['get32b']
    return F, W
def callers(W):
    C = {}
    for i, w in enumerate(W):
        if w >> 23 in (0x66, 0x64): C.setdefault(0x4000 + 4 * (i + sx(w >> 7 & 0xffff, 16)), []).append((0x4000 + 4 * i, w >> 23 == 0x66 and w & 127 == 0))
    return C
def build(cfg):
    img = bytearray(program(cfg.get('program') or cfg['image'])); F, W = find(img); C = callers(W); num = lambda x: int(x, 16) if isinstance(x, str) else x; N = cfg.get('lines', 64); O = cfg['out'].rstrip('/') + '/'; os.makedirs(O, exist_ok=True); LS, TG, DT, EA = (num(cfg[k]) for k in ('ls', 'tags', 'data', 'ext_ea'))
    assert N in (32, 64, 128) and TG % (16 * N) == 0 and DT % (128 * N) == 0 and LS % 16 == 0 and EA % 16 == 0
    one = lambda n: F[n][0] if F.get(n) else None; wp = one('wait_ppe_jobs'); g32 = one('get32')
    wsl(BIN + 'gcc', '-c', '-x', 'assembler-with-cpp', '-Wa,' + ','.join('--defsym,%s=%d' % x for x in (('TAGM', TG), ('TAGC', TG + 16 * N), ('DATM', DT), ('DATC', DT + 128 * N), ('N', N))), '-o', lin(O) + 'ext.o', lin(D) + 'linecache.S')
    wsl(BIN + 'ld', '-e', '_start', '-Ttext', '%#x' % LS, '--defsym', 'wait_ppe_jobs=%#x' % (wp or LS), '-o', lin(O) + 'ext.elf', lin(O) + 'ext.o'); wsl(BIN + 'objcopy', '-O', 'binary', '-j', '.text', lin(O) + 'ext.elf', lin(O) + 'ext.bin'); e = open(O + 'ext.bin', 'rb').read(); e += bytes(-len(e) % 16); open(O + 'ext.bin', 'wb').write(e)
    S = {l.split()[2]: int(l.split()[0], 16) for l in wsl(BIN + 'nm', lin(O) + 'ext.elf').splitlines()}; bn = cfg.get('boot', 'get32b'); B0 = one(bn); same = bn == 'get32b' and F['get32'] != F['get32b']
    wsl(BIN + 'gcc', '-c', '-x', 'assembler-with-cpp', '-Wa,' + ','.join('--defsym,%s=%d' % x for x in (('EXT_EA', EA), ('EXT_LS', LS), ('EXT_SIZE', len(e)))), '-o', lin(O) + 'boot.o', lin(D) + 'boot.S')
    wsl(BIN + 'ld', '-e', '_start', '-Ttext', '%#x' % B0, '--defsym', 'instead=%#x' % (g32 if same else B0), '--defsym', 'ext_entry=%#x' % LS, '-o', lin(O) + 'boot.elf', lin(O) + 'boot.o'); wsl(BIN + 'objcopy', '-O', 'binary', '-j', '.text', lin(O) + 'boot.elf', lin(O) + 'boot.bin'); b = open(O + 'boot.bin', 'rb').read(); assert len(b) <= dict((q[0], q[2]) for q in REF)[bn]
    T = {}; sites = cfg.get('sites', 'all'); sites = sites if sites == 'all' else {num(x) for x in sites}; no = {num(x) for x in cfg.get('not', [])}; co = {num(x) for x in cfg.get('const', [])}; bl = {num(x) for x in cfg.get('blocks', [])}; tail = []
    for n, f in (('get8', '8'), ('get16', '16'), ('get32', '32'), ('get32b', '32'), ('get64', '64')):
        if n == 'get64' and not cfg.get('get64'): continue
        for a0 in F[n]:
            for a, call in C.get(a0, []):
                r = a + 4
                if r in no or sites != 'all' and r not in sites: continue
                if not call: tail.append('%x' % a); continue                    # jump at the end of a function: stays (rare)
                T[a] = S[('c' if r in co else 'm') + f]
    for a, call in C.get(one('getblock'), []):
        if a + 4 in bl: assert call; T[a] = S['mblk']
    if wp:
        for a, call in C.get(wp, []): assert call, hex(a); T[a] = S['await']
    H = {}
    for q in REF:
        if len(q) > 3:
            for a in F[q[0]]: H[a + q[4] - q[1]] = S[q[3]]
    X = {}; w32 = lambda a: W[(a - 0x4000) // 4]
    for a, t in T.items(): X[a] = 0x33000000 | (t - a >> 2 & 0xffff) << 7; assert -32768 <= (t - a) // 4 < 32768, 'too far: %x' % a
    for a, t in H.items(): assert w32(a) >> 24 == 0x7f and w32(a) & 127 == 0, 'hook %x is no heqi' % a; X[a] = 0x33000000 | (t - a >> 2 & 0xffff) << 7 | 2; assert -32768 <= (t - a) // 4 < 32768
    for i, w in enumerate(W):                                                 # hints in front of the changed calls
        if w >> 25 == 0x09:
            a = 0x4000 + 4 * i; o = (w >> 23 & 3) << 7 | w & 127; b_ = a + 4 * sx(o, 9)
            if b_ in T: X[a] = w & ~(0xffff << 7) | (T[b_] - a >> 2 & 0xffff) << 7
    assert w32(0x4000) >> 25 == 0x21 and w32(0x4004) >> 25 == 0x21, 'the program does not begin with free words'; X[0x4004] = 0x33000000 | (B0 + 8 - 0x4004 >> 2 & 0xffff) << 7 | 79
    for i in range(0, len(b), 4): X[B0 + i] = struct.unpack('>I', b[i:i + 4])[0]
    J = {'%x' % a: ['%08x' % w32(a), '%08x' % w] for a, w in sorted(X.items()) if w != w32(a)}; json.dump(J, open(O + 'words.json', 'w', newline='\n'), indent=0)
    for a, w in X.items(): struct.pack_into('>I', img, a - 0x4000, w)
    open(O + 'img.bin', 'wb').write(img); return dict(S=S, sites=T, hooks=H, F=F, words=J, tail=tail, ext=len(e), boot=(B0, len(b), same))
if __name__ == '__main__':
    if sys.argv[1] == 'find':
        img = program(sys.argv[2]); F, W = find(img); C = callers(W); end = 0x4000 + len(img)
        for q in REF: print('%-15s %-22s calls %s' % (q[0], ' '.join('%x' % a for a in F[q[0]]) or '-', ' '.join('%x%s' % (a, '' if c else ' (jump)') for f in F[q[0]] for a, c in C.get(f, []))[:300]))
        print('image 4000..%x (zero data behind it)' % end)
    else:
        R = build(json.load(open(sys.argv[2]))); print('changed words', len(R['words']), 'read places', len(R['sites']), 'hooks', len(R['hooks']), 'jumps left', R['tail'], 'extension', R['ext'], 'bytes, loader', R['boot']); print({k: '%x' % v for k, v in R['S'].items() if k[:1] in 'mcdfai' and v > 0x4000})
