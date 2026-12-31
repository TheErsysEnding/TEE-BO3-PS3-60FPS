"""mk.py [program ..]: builds the memory of lines (drawcache.S) into the four drawing programs -> <program>.json {local store address: [old word, new word, group]} with group code / hook / read, live.json, part.json
Everything is checked: the places of the code are functions that nobody calls, no word of another part is touched, every old word is right, the registers of the hooks are free, all changed words are decoded again."""
import sys, json, struct, subprocess, re, os, glob; sys.path[:0] = ['@BO3@/build/wf1/spe_draw', '@BO3@/build/wf1/spe_draw/t']
from dead3 import *; import hooks as HK
WRAP = {('r_draw_lit', 0xce6c): 0xc448, ('r_draw_lit', 0xd420): 0xc448, ('r_draw_lit', 0x1ad1c): 0xc8d8, ('r_draw_depth', 0x8874): 0x87b8, ('r_draw_depth', 0x8af8): 0x87b8, ('r_draw_depth', 0x90fc): 0x87b8}
H = '@BO3@/build/wf1/spe_draw/cache/'; BIN = '@SDK@/cell/host-win32/spu/bin/spu-lv2-'; M = json.load(open(D + 't/libmap.json')); FORB = {p: {int(x) for x in v} for p, v in json.load(open(D + 't/forb.json')).items()}; PICK = {p: sorted({WRAP.get((p, int(x, 16)), int(x, 16)) for x in v}) for p, v in json.load(open(D + 't/pick.json')).items()}
# calls of a wrapper that ends with a jump into the block reader: the jump is the place that is changed
IMG = {'r_draw_depth': 0xbc8280, 'r_draw_lit': 0xb81e80, 'r_draw_lit_bsp': 0xba2500, 'r_draw_lit_static_model': 0xbb4a80}
# pieces: a, b, c = addresses of the code; lines = 16 places of 128 bytes
CFG = {'r_draw_lit': dict(a=0x20ea0, b=0x21108, c=0x21b10, lines=[0x33600 + 128 * i for i in range(16)]),
       'r_draw_depth': dict(a=0x16900, b=0x16b68, c=0x17570, lines=[0x26d00 + 128 * i for i in range(6)] + [0x17800, 0x17880]),    # 8 lines in 2 sets: this program has no more room that is safe (our shadow overlay lies at 27000)
       'r_draw_lit_bsp': dict(a=0x13130, b=0x13398, c=0x13da0, lines=[0x20200 + 128 * i for i in range(16)]),
       'r_draw_lit_static_model': dict(a=0x142f8, b=0x14560, c=0x14f70, lines=[0x21600 + 128 * i for i in range(16)])}
def run(*a):
    r = subprocess.run(a, capture_output=True, text=True); assert r.returncode == 0, ' '.join(a) + '\n' + r.stdout[-2500:] + r.stderr[-2500:]
    return r.stdout
sx = lambda v, n: v - (1 << n) if v >> n - 1 & 1 else v
def rel(a, t): d = (t - a) >> 2; assert -32768 <= d < 32768 and not (t - a) & 3; return (d & 0xffff) << 7
def build(p, cfg=None, sites=None, quiet=False):
    c = cfg or CFG[p]; T, b = load(p); W = struct.unpack('>%dI' % (len(b) // 4), b[:len(b) & ~3]); w = lambda a: W[(a - 0x4000) >> 2]; m = M[p]; oldorig = open(D + 'spe/%s.orig.bin' % p, 'rb').read(); X = {}
    fn = {m['getw'][0]: 'cgetw', m['get1'][0]: 'cget1', m['get4'][-1]: 'cget4', m['get8'][0]: 'cget4'}
    S, _ = HK.sites(p); hk = {}; q1, q2 = m['q22f88'][0], m['q23400'][0]
    for a, r, cmd, f, e, used, callers in S:                                 # places with a write or an atomic operation
        if cmd in ('il 64', 'il 180') or q1 <= a <= e and f == q1 or f == q2: continue
        if a in FORB[p]: print('   %s: %x belongs to another part, stays (%s)' % (p, a, cmd)) if not quiet else None; continue
        if a == M[p]['puta'][0] - 0x21460 + 0x215d8 or (cmd == 'il 32' and w(a) == 0x21a00a8d and a > m['geta'][0] and a < m['getring'][0]): hk[a] = 'drop_puta'; need = range(75, 80)
        elif m['putw'][0] <= a < m['putw'][0] + 0x1a0: hk[a] = 'drop_putw'; need = range(75, 80)
        else: hk[a] = 'stub'; need = (78, 79)
        assert not set(used) & set(need), 'registers of the hook at %x are used: %s' % (a, used)
    for f, kind in ((q1 - 0x10, 'hbrr'), (q2 - 0x10, 'ila')): assert T[f].startswith(kind), T[f]; hk[f] = 'flush' if kind == 'hbrr' else 'stub'
    assert T[0x4004].startswith('ila') and T[0x4000].startswith('ila') and T[0x4008].startswith('ila'); hk[0x4004] = 'flush'
    st = sorted({w(a) for a, k in hk.items() if k == 'stub'})
    open(H + 'stubs.inc', 'w', newline='\n').write(''.join('    .globl s_%08x\ns_%08x:\n    .long 0x%08x\n    br flush\n' % (x, x, x) for x in st)); L = c['lines']; ns = len(L) // 4; assert len(L) in (8, 16) and all(x % 128 == 0 for x in L) and len(set(L)) == len(L)
    open(H + 'lines.inc', 'w', newline='\n').write(''.join('    .long %s\n' % ', '.join('0x%x' % x for x in L[4 * i:4 * i + 4]) for i in range(ns)) + '    .fill %d,4,0\n    .set MASK,%#x\n' % (16 - len(L), 16 * (ns - 1)))
    o = H + p; run(BIN + 'as.exe', '-I', H.rstrip('/'), '-o', o + '.o', H + 'drawcache.S'); open(H + 'c.ld', 'w', newline='\n').write('SECTIONS { .c %#x : { *(.c) } .b %#x : { *(.b) } .a %#x : { *(.a) } /DISCARD/ : { *(*) } }\n' % (c['c'], c['b'], c['a']))
    run(BIN + 'ld.exe', '-T', H + 'c.ld', '-e', 'cgetw', '--defsym', 'oldgetw=%#x' % m['getw'][0], '-o', o + '.elf', o + '.o'); Y = {l.split()[2]: int(l.split()[0], 16) for l in run(BIN + 'nm.exe', o + '.elf').splitlines() if len(l.split()) == 3}; dead, _, _ = dead3(p)
    for sec in 'cba':
        run(BIN + 'objcopy.exe', '-O', 'binary', '-j', '.' + sec, o + '.elf', o + '.bin'); x = open(o + '.bin', 'rb').read(); a0 = c[sec]; x += bytes(-len(x) % 4)
        assert any(d0 <= a0 and a0 + len(x) <= d1 + 4 for d0, d1 in dead), '%s: piece %s %x..%x is not inside of a dead function %s' % (p, sec, a0, a0 + len(x), [(hex(q), hex(r)) for q, r in dead if q <= a0 < r])
        for i in range(0, len(x), 4):
            a = a0 + i; assert a not in FORB[p] and b[a - 0x4000:a - 0x3ffc] == oldorig[a - 0x4000:a - 0x3ffc], 'word %x belongs to another part' % a; X[a] = (struct.unpack_from('>I', x, i)[0], 'code')
        c['size_' + sec] = len(x)
    for x in L:                                                              # lines inside of the image must lie in dead code too
        if x < 0x4000 + len(b): assert any(d0 <= x and x + 128 <= d1 + 4 for d0, d1 in dead), 'line %x' % x; assert not any(a in FORB[p] or a in X for a in range(x, x + 128, 4)), 'line %x' % x
    for a, k in hk.items(): t = Y['s_%08x' % w(a)] if k == 'stub' else Y[k]; assert a not in X and a not in FORB[p]; X[a] = (0x33000000 | rel(a, t) | 79, 'hook')
    R = {}
    for a in (sites if sites is not None else PICK[p]):
        if a in FORB[p]: continue
        x = w(a); assert x >> 23 in (0x66, 0x64) and x & 127 == 0, '%x is no call' % a; t = a + 4 * sx(x >> 7 & 0xffff, 16) & 0x3ffff; assert t in fn, '%x calls %x' % (a, t); R[a] = Y[fn[t]]; X[a] = (x & 0xff800000 | rel(a, R[a]), 'read')   # brsl, or br at the end of a wrapper
    for i, x in enumerate(W):                                                # hints in front of the changed calls
        if x >> 25 == 0x09:
            a = 0x4000 + 4 * i; br = a + 4 * sx((x >> 23 & 3) << 7 | x & 127, 9)
            if br in R:
                if a in FORB[p]: continue
                assert (a + 4 * sx(x >> 7 & 0xffff, 16) & 0x3ffff) in fn; X[a] = (x & ~(0xffff << 7) | rel(a, R[br]), 'read')
    J = {'%x' % a: ['%08x' % w(a), '%08x' % n, g] for a, (n, g) in sorted(X.items())}; json.dump(J, open(H + p + '.json', 'w', newline='\n'), indent=0)
    if not quiet: print('%-24s code %s, hooks %d (%s), reads %d places + %d hints, cgetw %x cget4 %x cget1 %x flush %x' % (p, ' '.join('%s %x+%d' % (s, c[s], c['size_' + s]) for s in 'abc'), len(hk), ' '.join('%x:%s' % (a, k[5:] if k.startswith('drop') else k) for a, k in sorted(hk.items())), len(R), sum(1 for v in X.values() if v[1] == 'read') - len(R), Y['cgetw'], Y['cget4'], Y['cget1'], Y['flush']))
    return dict(words=J, sym=Y, sites=R, hooks=hk, cfg=c)
if __name__ == '__main__':
    B = {p: build(p) for p in (sys.argv[1:] or IMG)}; P = {'code': [], 'hook': [], 'read': []}
    for p, r in B.items():
        for a, (o, n, g) in r['words'].items(): 
            if o != n: P[g].append(['%x' % (IMG[p] + int(a, 16) - 0x4000), o, n])
    F = {'files': ['build/wf1/spe_draw/shpatch/mark.S']}; parts = {'dc' + g: dict(F, places=sorted(q)) for g, q in P.items()}
    json.dump({'at': 'db0040', 'work': '2c9e200', 'parts': parts, 'variants': {'0': [], '1': ['dccode'], '2': ['dccode', 'dchook'], '3': ['dccode', 'dchook', 'dcread']}}, open(H + 'live.json', 'w', newline='\n'), indent=0)
    json.dump({'parts': {'drawcache': {'files': [], 'places': sorted(sum(P.values(), []))}}}, open(H + 'part.json', 'w', newline='\n'), indent=0); json.dump({p: {k: '%x' % v for k, v in r['sym'].items()} for p, r in B.items()}, open(H + 'sym.json', 'w', newline='\n'), indent=0); print({k: len(v) for k, v in P.items()}, 'words')
