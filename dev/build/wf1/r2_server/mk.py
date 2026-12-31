"""mk.py: makes one assembler file per part (entry file .S + compiled C) -> parts/<name>.S, and builds it at an address (same commands as partlive.py).
import mk; code, sym = mk.build('pose2', 0xd3ed00, WORK=0x2c9eb00); mk.places('pose2', sym) -> [(addr, word)]"""
import sys, os, re, subprocess, json, struct
D = '@BO3@/build/wf1/r2_server/'; BIN = '@SDK@/cell/host-win32/ppu/bin/ppu-lv2-'
CF = ['-O2', '-fno-builtin', '-fno-strict-aliasing', '-fno-jump-tables', '-mcpu=cell', '-maltivec', '-Wall']
PL = {'pose2': [['630100', 'b .pb_hit'], ['630d74', 'b .pb_geo'], ['5efcb4', 'bl h_svpose'], ['116a8c', 'bl .pb_par'], ['191ec8', 'bl h_clpose']],
      'ik': [['68c7cc', 'b ik_ask']],
      'link': [['5eec80', 'b rl_link']],
      'occ': [['3ee718', 'b oc_loop']]}
def run(*a):
    r = subprocess.run(a, capture_output=True, text=True)
    if r.returncode: sys.exit(' '.join(a)[-400:] + '\n' + r.stdout[:3000] + r.stderr[:3000])
    if r.stderr.strip() and '_start; not setting' not in r.stderr: print(r.stderr[:2500])
    return r.stdout
def clean(t):
    """compiler output -> only the code: no descriptors, nothing for debuggers, calls into the game without the dot of the C name"""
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
def gen(n, defs=()):
    e = open(D + n + '/' + n + '.S', encoding='utf8').read(); s = ''; c = D + n + '/' + n + '.c'
    if os.path.exists(c):
        run(BIN + 'gcc.exe', '-S', *CF, *defs, c, '-o', D + 't/' + n + '.s'); s = clean(open(D + 't/' + n + '.s').read())
        f = re.findall(r'^(\.[a-z]\w*):', s, re.M); s = '\n\t.text\n\t.align 2\n' + ''.join('\t.globl %s\n' % x for x in f if not x.startswith('.L')) + s
        for x in set(re.findall(r'\bbl \.([a-z]\w*)', s)): assert '.%s' % x in f or ('.%s:' % x) in e, 'unknown function ' + x
    t = '# %s. Made by mk.py from r2_server/%s/%s.S%s, do not edit here.\n' % (n, n, n, ' and %s.c' % n if s else '') + e.rstrip('\n') + '\n' + s
    open(D + 'parts/' + n + '.S', 'w', encoding='utf8', newline='\n').write(t); return D + 'parts/' + n + '.S'
def build(n, at, cdefs=(), regen=True, **defs):
    if regen: gen(n, cdefs)
    p = D + 'parts/' + n + '.S'; o = D + 't/' + n + '.o'; e = D + 't/' + n; s = open(p, encoding='utf8').read(); T = {'a' + k: int(k, 16) for k in re.findall(r'\ba([0-9a-f]{5,7})\b', s)}
    run(BIN + 'gcc.exe', '-c', '-x', 'assembler', '-mcpu=cell', '-maltivec', *['-Wa,--defsym,%s=%d' % (k, v) for k, v in defs.items()], '-o', o, p)
    run(BIN + 'ld.exe', '-m', 'elf64_lv2', '-nostdlib', '-e', '_start', '-Ttext', hex(at), *[x for k, v in T.items() for x in ('--defsym', '%s=%#x' % (k, v))], '-o', e + '.elf', o); run(BIN + 'objcopy.exe', '-O', 'binary', '-j', '.text', e + '.elf', e + '.bin')
    for l in run(BIN + 'objdump.exe', '-h', e + '.elf').splitlines():
        q = l.split(); assert not (len(q) > 3 and q[0].isdigit() and q[1].split('.')[1] in ('toc', 'rodata', 'data', 'bss', 'sdata', 'got') and int(q[2], 16)), 'constants outside the code: ' + l
    b = open(e + '.bin', 'rb').read(); b += bytes(-len(b) % 4); return b, {l.split()[2]: int(l.split()[0], 16) for l in run(BIN + 'nm.exe', e + '.elf').splitlines() if len(l.split()) == 3}
def word(a, w, sym):
    q = w.split()
    if len(q) == 1: return int(w, 16)
    return 0x48000000 | (sym[q[1]] - a) & 0x3fffffc | (q[0] == 'bl')
PJ = json.load(open('@BO3@/build/patch/zm_t35s.parts.json'))
def old_sym(part, k): return PJ['parts'][part]['sym'][k]
# parts that take the place of one of our older parts: many calls in zm_t35s.elf go straight to the old part (list "direct"), so for a test in the running game the entries of the old part are changed
LIVE = {'pose2': [[old_sym('attack_fire_pose', k), 'b ' + k] for k in ('.pb_hit', '.pb_geo', 'h_svpose', '.pb_par', 'h_clpose')]}
_E = {}
def oldword(a):
    if not _E:
        f = open('@BO3@/build/patch/zm_t35s.elf', 'rb').read(); h = struct.unpack_from('>Q', f, 32)[0]; _E['f'] = f; _E['s'] = [struct.unpack_from('>IIQQQQ', f, h + 56 * i) for i in range(struct.unpack_from('>H', f, 56)[0])]
    for t, fl, o, v, q, fs in _E['s']:
        if t == 1 and v <= a < v + fs: return struct.unpack_from('>I', _E['f'], o + a - v)[0]
def places(n, sym, live=True): return [(int(a, 16), word(int(a, 16), w, sym)) for a, w in (LIVE.get(n) if live and n in LIVE else PL[n])]
def patch(n, at, **k):
    """-> list for sv.mk(extra=..)"""
    b, y = build(n, at, **k); return [(at, b)] + [(a, struct.pack('>I', w)) for a, w in places(n, y)], y, len(b)
if __name__ == '__main__':
    at = 0xd3ed00
    for n in sys.argv[1:]: b, y = build(n, at, WORK=0x2c9eb00, SETS=8); print(n, 'at %x' % at, len(b), 'bytes', {k: '%x' % v for k, v in y.items() if not k.startswith(('.L', 'L'))}); at += len(b) + 127 & ~127
