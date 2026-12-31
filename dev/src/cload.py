"""Own C and assembler code for the running game: build(files, address) -> (bytes, symbols)"""
import subprocess, re, os; BIN = '@SDK@/cell/host-win32/ppu/bin/ppu-lv2-'; O = '@BO3@/build/pred/'
def run(*a):
    r = subprocess.run(a, capture_output=True, text=True); assert r.returncode == 0, r.stdout[:2000] + r.stderr[:2000]
    if r.stderr.strip(): print(r.stderr[:1200])
    return r.stdout
def build(files, at, defs=(), out='cload'):
    ob, T = [], {}
    for p in files:
        o = O + os.path.basename(p) + '.o'; ob.append(o); s = open(p, encoding='utf8').read(); T.update({'a' + k: int(k, 16) for k in re.findall(r'\ba([0-9a-f]{5,6})\b', s)}) if p.endswith('.S') else None
        run(BIN + 'gcc.exe', '-c', *(['-x', 'assembler'] if p.endswith('.S') else ['-O2', '-fno-builtin', '-fno-strict-aliasing', '-fno-jump-tables', '-mcpu=cell', '-Wall']), *['-D' + d for d in defs if p.endswith('.c')], p, '-o', o)
    run(BIN + 'ld.exe', '-m', 'elf64_lv2', '-nostdlib', '-e', '_start', '-Ttext', hex(at), *[x for k, v in T.items() for x in ('--defsym', '%s=%#x' % (k, v))], '-o', O + out + '.elf', *ob); run(BIN + 'objcopy.exe', '-O', 'binary', '-j', '.text', O + out + '.elf', O + out + '.bin')
    for l in run(BIN + 'objdump.exe', '-h', O + out + '.elf').splitlines():                 # data of its own would be missing in the game
        q = l.split(); assert not (len(q) > 3 and q[0].isdigit() and q[1].split('.')[1] in ('toc', 'rodata', 'data', 'bss', 'sdata', 'got', 'rodata1') and int(q[2], 16)), 'constants outside the code: ' + l
    sym = {l.split()[2]: int(l.split()[0], 16) for l in run(BIN + 'nm.exe', O + out + '.elf').splitlines() if len(l.split()) == 3}; b = open(O + out + '.bin', 'rb').read(); return b + bytes(-len(b) % 4), sym
