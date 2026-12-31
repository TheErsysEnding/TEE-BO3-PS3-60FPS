"""Less frequent server work in the running match: srvload.py on | off | dry.   Every part has its own mask word (0 = as in the original), set with w32:
execute only if ((frame [^ entity number]) & mask) == 0"""
import sys, re, struct, subprocess; sys.path.insert(0, '@BO3@/src'); sys.stdout.reconfigure(encoding='utf8', errors='replace')
from ldfile import *; from ps3 import *; from remote import send
B = '@SDK@/cell/host-win32/ppu/bin/ppu-lv2-'; W = '@BO3@/build/srv/'; CODE, MASK = 0xdcc000, 0x32a80000
FRAME = 'lis 11,0x174; lwz 11,0x5368(11); '; ENT = 'lwz 12,4(3); lwz 12,0(12); ' + FRAME + 'xor 11,11,12; '
#        name: (call at, original word, called function, start of the routine, what to do when left out)
PARTS = {'look':   (0x2eb1e8, 0x480CA559, 0x3b5740, FRAME, 'li 3,0; blr'),
         'silh':   (0x8601dc, 0x48014CE5, 0x874ec0, FRAME, 'li 3,0; blr'),
         'bt':     (0x2926f4, 0x480011E5, 0x2938d8, ENT, 'b T_293d60'),
         'tree':   (0x292818, 0x4BFFFE39, 0x292650, ENT, 'li 3,0; blr'),
         'threat': (0x6ab7f8, 0x4801FCD9, 0x6cb4d0, ENT, 'li 3,0; blr'),
         'touch':  (0x6aec48, 0x4BBF9DA5, 0x2a89ec, 'lwz 12,0(3); ' + FRAME + 'xor 11,11,12; ', 'li 3,0; blr'),
         'pathend':(0x6acbf0, 0x4BDE1685, 0x48e274, None, None)}
M = {n: MASK + 4 * i for i, n in enumerate(PARTS)}
def source():
    s = '.machine ppc64\n.text\n.globl _start\n_start:\n'
    for n, (at, old, fn, st, skip) in PARTS.items():
        m = 'lis 12,%#x; lwz 12,%#x(12); ' % (M[n] >> 16, M[n] & 0xffff)
        if st: s += 'sw_%s: %s%sand. 11,11,12; beq 1f; %s\n1: b T_%x\n .align 4\n' % (n, st, m, skip, fn)
        else: s += '''sw_pathend: %scmpwi 12,0; beq 1f; lwz 12,4(3); lfs 0,432(12); lfs 13,852(3); fsubs 0,0,13; lfs 13,436(12); lfs 12,856(3); fsubs 13,13,12; fmuls 0,0,0; fmadds 0,13,13,0
 lis 12,c4096@h; ori 12,12,c4096@l; lfs 13,0(12); fcmpu 0,0,13; ble 1f; li 3,0; blr\n1: b T_%x\n .align 4\nc4096: .long 0x45800000\n .align 4\n''' % (m, fn)
    return s
def run(*a): r = subprocess.run(a, capture_output=True, text=True); assert r.returncode == 0, r.stderr[:600]; return r.stdout
def build():
    import os; os.makedirs(W, exist_ok=True); s = source(); open(W + 'srv.S', 'w', newline='\n').write(s); T = sorted(set(re.findall(r'T_([0-9a-f]+)', s)))
    run(B + 'as.exe', '-a64', '-o', W + 'srv.o', W + 'srv.S'); run(B + 'ld.exe', '-m', 'elf64_lv2', '-nostdlib', '-Ttext', hex(CODE), *[x for t in T for x in ('--defsym', 'T_%s=0x%s' % (t, t))], '-o', W + 'srv.elf', W + 'srv.o')
    run(B + 'objcopy.exe', '-O', 'binary', '-j', '.text', W + 'srv.elf', W + 'srv.bin'); sym = {l.split()[2]: int(l.split()[0], 16) for l in run(B + 'nm.exe', W + 'srv.elf').splitlines() if len(l.split()) == 3}
    b = open(W + 'srv.bin', 'rb').read(); b += bytes(-len(b) % 4); assert len(b) < 0x3000; return b, sym
bl = lambda a, t: 0x48000001 | (t - a) & 0x3fffffc
if __name__ == '__main__':
    b, sym = build(); exe = open('@BO3@/input/EBOOT.elf', 'rb').read()
    for n, (at, old, fn, *_) in PARTS.items():
        w = struct.unpack('>I', exe[at - 0x10000:at - 0x10000 + 4])[0]; assert w == old and bl(at, fn) == old, (n, hex(w)); print('%-8s %x: %08x -> %08x  Maske %x' % (n, at, old, bl(at, sym['sw_' + n]), M[n]))
    mode = sys.argv[1]
    if mode == 'dry': print(run(B + 'objdump.exe', '-d', W + 'srv.elf')); sys.exit()
    f = ftp()
    import json; J = W + 'before.json'; from rd import R as rd_; R = lambda: (lambda r: {n: r[at][0] for n, (at, *_) in PARTS.items()})(rd_(f, [(at, 1) for at, *_ in PARTS.values()]))
    if mode == 'on':                                                          # keep the words that were there (the measuring build has its own calls at some places)
        now = R(); print({n: '%08x' % w for n, w in now.items()})
        if all(now[n] != bl(PARTS[n][0], sym['sw_' + n]) for n in PARTS): json.dump(now, open(J, 'w'))
    if mode == 'on': print(load(f, [(CODE, b), words(MASK, *[0] * len(PARTS))] + [words(at, bl(at, sym['sw_' + n])) for n, (at, *_) in PARTS.items()])[-160:])
    if mode == 'off': print(load(f, [words(MASK, *[0] * len(PARTS))] + [words(PARTS[n][0], w) for n, w in json.load(open(J)).items()])[-160:])
    f.quit()
