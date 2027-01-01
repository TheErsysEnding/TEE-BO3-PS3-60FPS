import sys, os, json, struct
sys.path.insert(0, '@BO3@/build/wf1/r2_waitdraw/sim')
sys.path.insert(0, '@BO3@/build/wf1/spe_lib')
from sim import Sim, SPUOPT
import linecache as lc

ELF = '@BO3@/build/patch/zm_t42s.elf'
OUT = '@BO3@/build/live/v23/spe_cache'
os.makedirs(OUT, exist_ok=True)

def build_tramp(cfg):
    img = bytearray(lc.program(cfg.get('program') or cfg['image']))
    F, W = lc.find(img); C = lc.callers(W)
    num = lambda x: int(x, 16) if isinstance(x, str) else x
    N = cfg.get('lines', 64); O = cfg['out'].rstrip('/') + '/'; os.makedirs(O, exist_ok=True)
    LS, TG, DT, EA = (num(cfg[k]) for k in ('ls', 'tags', 'data', 'ext_ea'))
    assert N in (32, 64, 128) and TG % (16 * N) == 0 and DT % (128 * N) == 0 and LS % 16 == 0 and EA % 16 == 0
    one = lambda n: F[n][0] if F.get(n) else None; wp = one('wait_ppe_jobs'); g32 = one('get32')
    lc.wsl(lc.BIN + 'gcc', '-c', '-x', 'assembler-with-cpp', '-Wa,' + ','.join('--defsym,%s=%d' % x for x in (('TAGM', TG), ('TAGC', TG + 16 * N), ('DATM', DT), ('DATC', DT + 128 * N), ('N', N))), '-o', lc.lin(O) + 'ext.o', lc.lin(lc.D) + 'linecache.S')
    lc.wsl(lc.BIN + 'ld', '-e', '_start', '-Ttext', '%#x' % LS, '--defsym', 'wait_ppe_jobs=%#x' % (wp or LS), '-o', lc.lin(O) + 'ext.elf', lc.lin(O) + 'ext.o')
    lc.wsl(lc.BIN + 'objcopy', '-O', 'binary', '-j', '.text', lc.lin(O) + 'ext.elf', lc.lin(O) + 'ext.bin')
    e = open(O + 'ext.bin', 'rb').read(); e += bytes(-len(e) % 16); open(O + 'ext.bin', 'wb').write(e)
    S = {l.split()[2]: int(l.split()[0], 16) for l in lc.wsl(lc.BIN + 'nm', lc.lin(O) + 'ext.elf').splitlines()}
    bn = cfg.get('boot', 'get32b'); B0 = one(bn); same = bn == 'get32b' and F['get32'] != F['get32b']
    lc.wsl(lc.BIN + 'gcc', '-c', '-x', 'assembler-with-cpp', '-Wa,' + ','.join('--defsym,%s=%d' % x for x in (('EXT_EA', EA), ('EXT_LS', LS), ('EXT_SIZE', len(e)))), '-o', lc.lin(O) + 'boot.o', lc.lin(lc.D) + 'boot.S')
    lc.wsl(lc.BIN + 'ld', '-e', '_start', '-Ttext', '%#x' % B0, '--defsym', 'instead=%#x' % (g32 if same else B0), '--defsym', 'ext_entry=%#x' % LS, '-o', lc.lin(O) + 'boot.elf', lc.lin(O) + 'boot.o')
    lc.wsl(lc.BIN + 'objcopy', '-O', 'binary', '-j', '.text', lc.lin(O) + 'boot.elf', lc.lin(O) + 'boot.bin')
    b = open(O + 'boot.bin', 'rb').read()
    max_b = dict((q[0], q[2]) for q in lc.REF)[bn]
    assert len(b) + 20 <= max_b, f'no trampoline room in {bn}: {len(b)}/{max_b}'

    # Build 1-instruction `br` trampolines inside unused tail of get32b for far call sites (|t-a| >= 0x20000)!
    tramp_pos = B0 + len(b)
    tramps = {}
    X = {}; w32 = lambda a: W[(a - 0x4000) // 4]
    def get_tramp(target):
        nonlocal tramp_pos
        if target not in tramps:
            assert tramp_pos + 4 <= B0 + max_b
            assert -32768 <= (target - tramp_pos) // 4 < 32768, f'tramp too far: {tramp_pos:#x} -> {target:#x}'
            X[tramp_pos] = 0x32000000 | ((target - tramp_pos) >> 2 & 0xffff) << 7   # br target
            tramps[target] = tramp_pos
            tramp_pos += 4
        return tramps[target]

    T = {}; sites = cfg.get('sites', 'all'); sites = sites if sites == 'all' else {num(x) for x in sites}
    no = {num(x) for x in cfg.get('not', [])}; co = {num(x) for x in cfg.get('const', [])}; bl = {num(x) for x in cfg.get('blocks', [])}; tail = []
    for n, f in (('get8', '8'), ('get16', '16'), ('get32', '32'), ('get32b', '32'), ('get64', '64')):
        if n == 'get64' and not cfg.get('get64'): continue
        for a0 in F[n]:
            for a, call in C.get(a0, []):
                r = a + 4
                if r in no or sites != 'all' and r not in sites: continue
                if not call: tail.append('%x' % a); continue
                t = S[('c' if r in co else 'm') + f]
                T[a] = t if -32768 <= (t - a) // 4 < 32768 else get_tramp(t)
    for a, call in C.get(one('getblock'), []):
        if a + 4 in bl:
            assert call
            t = S['mblk']
            T[a] = t if -32768 <= (t - a) // 4 < 32768 else get_tramp(t)
    if wp:
        for a, call in C.get(wp, []):
            assert call, hex(a)
            t = S['await']
            T[a] = t if -32768 <= (t - a) // 4 < 32768 else get_tramp(t)
    H = {}
    for q in lc.REF:
        if len(q) > 3:
            for a in F[q[0]]: H[a + q[4] - q[1]] = S[q[3]]
    for a, t in T.items():
        X[a] = 0x33000000 | (t - a >> 2 & 0xffff) << 7
        assert -32768 <= (t - a) // 4 < 32768, f'still too far: {a:#x} -> {t:#x}'
    for a, t in H.items():
        assert w32(a) >> 24 == 0x7f and w32(a) & 127 == 0, 'hook %x is no heqi' % a
        X[a] = 0x33000000 | (t - a >> 2 & 0xffff) << 7 | 2
        assert -32768 <= (t - a) // 4 < 32768
    for i, w in enumerate(W):
        if w >> 25 == 0x09:
            a = 0x4000 + 4 * i; o = (w >> 23 & 3) << 7 | w & 127; b_ = a + 4 * lc.sx(o, 9)
            if b_ in T:
                t = T[b_]
                assert -32768 <= (t - a) // 4 < 32768
                X[a] = w & ~(0xffff << 7) | (t - a >> 2 & 0xffff) << 7
    assert w32(0x4000) >> 25 == 0x21 and w32(0x4004) >> 25 == 0x21
    X[0x4004] = 0x33000000 | (B0 + 8 - 0x4004 >> 2 & 0xffff) << 7 | 79
    for i in range(0, len(b), 4): X[B0 + i] = struct.unpack('>I', b[i:i + 4])[0]
    J = {'%x' % a: ['%08x' % w32(a), '%08x' % w] for a, w in sorted(X.items()) if w != w32(a)}
    json.dump(J, open(O + 'words.json', 'w', newline='\n'), indent=0)
    for a, w in X.items(): struct.pack_into('>I', img, a - 0x4000, w)
    open(O + 'img.bin', 'wb').write(img)
    return dict(S=S, sites=T, hooks=H, F=F, words=J, tail=tail, ext=len(e), boot=(B0, len(b), same), tramps=len(tramps))

SPECS = [
    ('model_skel', 0x1cc5a70, 0x00cd3e80, '2c000', '2e000', '30000', 64, ['4818', '4d5c', '5c70', '7618', '87cc', 'c38c', 'c3d4']),
    ('dobj_skin',  0x1cc5a48, 0x00cb6500, '31000', '32000', '34000', 64, ['4820', '4d64', '5c78', '7620', '87d4', 'a17c', 'f984', 'f9cc']),
    ('dobj_skel',  0x1cc5a20, 0x00cc6580, '25000', '27000', '28000', 64, ['4818', '4d5c', '5c70', '7618', '87cc', 'd734', 'd77c']),
]

def run_snap(snap, patch_mod=None, warm=True):
    S = Sim(snap, ELF, order='lazy', skip=[])
    if warm:
        S.m.call(SPUOPT, 6, 1)
    if patch_mod:
        name, rec, img_bytes, ext_bytes, ext_ea = patch_mod
        img_ea = 0x42000000
        S.m.map(0x42000000, 0x100000)
        S.m.write(img_ea, img_bytes)
        S.m.write(ext_ea, ext_bytes)
        S.m.w32(rec + 12, img_ea)
    S.picture()
    stats = {}
    for j in S.done:
        k = S.name(j)
        q = stats.setdefault(k, [0, 0, 0, 0])
        q[0] += 1
        if len(j.res) > 1:
            q[1] += j.res[0]; q[2] += j.res[2]; q[3] += j.res[3]
    chg = {}
    for a, o, b in S.m.changed():
        if 0x41000000 <= a < 0x43000000 or 0x2c90e40 <= a < 0x2ca0000: continue
        if a in (0x1cc5a7c, 0x1cc5a54, 0x1cc5a2c): continue
        chg[a] = bytes(b)
    return stats, chg

base = {snap: run_snap(snap, None, warm=True) for snap in ('fire', 'r20c')}
print('Baselines ready.', flush=True)

EXT_EA_TMP = 0x42080000
for name, rec, orig_ea, ls, tags, data, lines, blks in SPECS:
    pdir = os.path.join(OUT, name)
    cfg = {'program': name, 'out': pdir.replace('\\', '/'), 'ls': ls, 'tags': tags, 'data': data, 'lines': lines, 'ext_ea': f'{EXT_EA_TMP:x}', 'sites': 'all', 'blocks': blks}
    R = build_tramp(cfg)
    img_b = open(os.path.join(pdir, 'img.bin'), 'rb').read()
    ext_b = open(os.path.join(pdir, 'ext.bin'), 'rb').read()
    ok_all = True; summary = []
    for snap in ('fire', 'r20c'):
        bstats, bchg = base[snap]
        nstats, nchg = run_snap(snap, (name, rec, img_b, ext_b, EXT_EA_TMP), warm=True)
        diffs = sum(1 for k in set(bchg) | set(nchg) if bchg.get(k) != nchg.get(k))
        bo = bstats.get(name, [0,0,0,0]); no = nstats.get(name, [0,0,0,0])
        summary.append(f'{snap}: {bo[1]/3.2e6:.3f}->{no[1]/3.2e6:.3f}ms (dma {bo[2]/3.2e6:.3f}->{no[2]/3.2e6:.3f}, gets {bo[3]}->{no[3]}, diffs={diffs})')
        if diffs != 0: ok_all = False
    nw, exsz, tr = len(R['words']), R['ext'], R['tramps']
    print(f'{name:14s} words={nw:3d} tramps={tr} ext={exsz:4d}B ok={ok_all} | ' + ' | '.join(summary), flush=True)
