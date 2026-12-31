"""mk.py [names]: makes one assembler file per part out of its entry file (.S) and its C file -> parts/<name>.S, builds it with the commands of partlive.py.
code, sym = build(name, at, WORK=..); conf(name, ...) -> entry of a config for partlive.py; the old words come from zm_t35s.elf"""
import sys, os, re, subprocess, json, struct
D = '@BO3@/build/wf1/r2_rays/'; BIN = '@SDK@/cell/host-win32/ppu/bin/ppu-lv2-'; ELF = os.environ.get('NEWELF', '@BO3@/build/patch/zm_t35s.elf')
CF = ['-O2', '-fno-builtin', '-fno-strict-aliasing', '-fno-jump-tables', '-mcpu=cell', '-maltivec', '-Wall', '-ffixed-cr2', '-ffixed-cr3', '-ffixed-cr4']
PL = {'fig': [('5efca4', 'b h_fsv'), ('191eb4', 'b h_fcl')], 'map': [('59a8a8', 'b t_tree')], 'pbox': [('966828', 'b t_box')], 'walk': [('192d0c', 'b w_move'), ('192354', 'b w_ray')]}
WK = {'fig': 10240}
EXTRA = {'fig': ['balls.S']}                          # finished assembler files that belong to the part
def run(*a):
    r = subprocess.run(a, capture_output=True, text=True)
    if r.returncode: sys.exit(' '.join(a)[-400:] + '\n' + r.stdout[:3000] + r.stderr[:3000])
    if r.stderr.strip() and '_start; not setting' not in r.stderr: print(r.stderr[:2500])
    return r.stdout
def clean(t):
    o = []; skip = False
    for l in t.split('\n'):
        q = l.strip()
        if q.startswith('.section') and '.opd' in q: skip = True; continue
        if q == '.previous': skip = False; continue
        if skip or not q or q.startswith(('.file', '.ident', '.size', '.type', '.toc', '.section', '#', '.globl', '.text')) or re.match(r'\.section', q): continue
        assert not re.match(r'\.(long|quad|byte|tc|short|hword|2byte|4byte|string)\b', q), 'data in the code: ' + q
        o.append(re.sub(r'\.(a[0-9a-f]{5,6})\b', r'\1', l.rstrip()))
    assert '@toc' not in '\n'.join(o) and '.LC' not in '\n'.join(o), 'constant outside the code'
    return '\n'.join(o) + '\n'
def path(n, defs=()): return D + ('t/%s_test.S' if defs else 'parts/%s.S') % n    # a test build (with flags) never touches parts/, which is what gets loaded into the game
def gen(n, defs=()):
    e = open(D + n + '/' + n + '.S', encoding='utf8').read(); s = ''; c = D + n + '/' + n + '.c'; os.makedirs(D + 't', exist_ok=True); os.makedirs(D + 'parts', exist_ok=True)
    if os.path.exists(c):
        run(BIN + 'gcc.exe', '-S', *CF, *defs, c, '-o', D + 't/' + n + '.s'); s = clean(open(D + 't/' + n + '.s').read())
        f = re.findall(r'^(\.[a-z]\w*):', s, re.M); s = '\n\t.text\n\t.align 2\n' + ''.join('\t.globl %s\n' % x for x in f if not x.startswith('.L')) + s
        for x in set(re.findall(r'\bbl \.([a-z]\w*)', s)): assert '.%s' % x in f or ('.%s:' % x) in e + ''.join(open(D + n + '/' + y, encoding='utf8').read() for y in EXTRA.get(n, ())), 'unknown function ' + x
    t = '# %s. Made by mk.py from r2_rays/%s/%s.S%s, do not edit here.\n' % (n, n, n, ' and %s.c' % n if s else '') + e.rstrip('\n') + '\n' + ''.join(open(D + n + '/' + x, encoding='utf8').read() for x in EXTRA.get(n, ())) + s
    open(path(n, defs), 'w', encoding='utf8', newline='\n').write(t)
    b = re.findall(r'^\s*(mfcr|mtcrf|lmw|stmw|lwa|lha|lhax|lwax|srawi\.|sraw|slw|srw|sld|srd|srad|mulhw|mullw\.)\b.*$', s, re.M); print('   slow instructions in %s: %s' % (n, {x: b.count(x) for x in set(b)}))
    return path(n, defs)
def build(n, at, cdefs=(), regen=True, **defs):
    if regen: gen(n, cdefs)
    p = path(n, cdefs); o = D + 't/' + n + '.o'; e = D + 't/' + n; s = open(p, encoding='utf8').read(); T = {'a' + k: int(k, 16) for k in re.findall(r'\ba([0-9a-f]{5,7})\b', s)}
    run(BIN + 'gcc.exe', '-c', '-x', 'assembler', '-mcpu=cell', '-maltivec', *['-Wa,--defsym,%s=%d' % (k, v) for k, v in defs.items()], '-o', o, p)
    run(BIN + 'ld.exe', '-m', 'elf64_lv2', '-nostdlib', '-e', '_start', '-Ttext', hex(at), *[x for k, v in T.items() for x in ('--defsym', '%s=%#x' % (k, v))], '-o', e + '.elf', o); run(BIN + 'objcopy.exe', '-O', 'binary', '-j', '.text', e + '.elf', e + '.bin')
    for l in run(BIN + 'objdump.exe', '-h', e + '.elf').splitlines():
        q = l.split(); assert not (len(q) > 3 and q[0].isdigit() and q[1].split('.')[1] in ('toc', 'rodata', 'data', 'bss', 'sdata', 'got') and int(q[2], 16)), 'constants outside the code: ' + l
    b = open(e + '.bin', 'rb').read(); b += bytes(-len(b) % 4); return b, {l.split()[2]: int(l.split()[0], 16) for l in run(BIN + 'nm.exe', e + '.elf').splitlines() if len(l.split()) == 3}
_c = {}
def old(a, elf=ELF):
    if elf not in _c: f = open(elf, 'rb').read(); h = struct.unpack_from('>Q', f, 32)[0]; _c[elf] = f, [struct.unpack_from('>IIQQQQQQ', f, h + 56 * i) for i in range(5)]
    f, S = _c[elf]
    for t, fl, o, v, q, fs, ms, al in S:
        if t == 1 and v <= a < v + fs: return struct.unpack_from('>I', f, o + a - v)[0]
def word(a, w, sym):
    q = w.split()
    return int(w, 16) if len(q) == 1 else 0x48000000 | (sym[q[1]] - a) & 0x3fffffc | (q[0] == 'bl')
def places(n, sym): return [(int(a, 16), word(int(a, 16), w, sym)) for a, w in PL[n]]
def entry(n, stat=0, **d):
    d = {k: v for k, v in d.items()}
    if n in WK: d['WORK'] = 'work+0'
    if stat: d['STAT'] = 1
    e = {'files': ['build/wf1/r2_rays/parts/%s.S' % n], 'places': [[a, '%08x' % old(int(a, 16)), w] for a, w in PL[n]]}
    if d: e['defs'] = d
    if n in WK: e['zero'] = WK[n]
    return e
def conf(names, f, at='d3ed00', work='2c9b900', stat=0):
    v = {'0': [], '1': list(names)}; v.update({str(i + 2): [x] for i, x in enumerate(names)} if len(names) > 1 else {})
    json.dump({'at': at, 'work': work, 'parts': {n: entry(n, stat) for n in names}, 'variants': v}, open(f, 'w', newline='\n'), indent=1)
if __name__ == '__main__':
    at = 0xd3ed00
    for n in sys.argv[1:]: b, y = build(n, at, WORK=0x2c9b900, STAT=1); print(n, 'at %x' % at, len(b), 'bytes', {k: '%x' % v for k, v in y.items() if at <= v < at + len(b) and not k.startswith(('.L', 'L'))}); at += len(b) + 127 & ~127
