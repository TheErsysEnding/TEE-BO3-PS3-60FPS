"""mk.py: builds the common block of the effect programs (ov.c) for local store 38b80.  Live form: out/live.bin = one stub of 128 bytes per program (loaded by the kernel instead of the program, fetches the block and jumps to it) and then the block, which fetches the image of the program from where it is and changes it in the local store.
out/ov.json {ea, size, sym, prog: {name: {stub, img, size, record, words}}}"""
import sys, subprocess, struct, re, json, os
D = '@BO3@/build/wf1/spe_fx/'; O = D + 'ov/'; B = '@SDK@/cell/host-win32/spu/bin/spu-lv2-'; LSB = 0x38b80; LINES = 0x3a180; os.makedirs(O + 'out', exist_ok=True)
def run(*a):
    r = subprocess.run(a, capture_output=True, text=True); assert r.returncode == 0, r.stdout[-3000:] + r.stderr[-3000:]
    if r.stderr.strip(): print(r.stderr[:3000])
    return r.stdout
def rel(a, to): return (to - a >> 2 & 0xffff) << 7
def br(a, to): return 0x32000000 | rel(a, to)
def brsl(a, to): return 0x33000000 | rel(a, to)
def asm(name, s): open(O + 'out/%s.S' % name, 'w', newline='\n').write(s); run(B + 'gcc.exe', '-c', '-o', O + 'out/%s.o' % name, O + 'out/%s.S' % name)
from places import P, IMG
SKIP = os.environ.get('SKIP', '').split(',')
def image(n): return bytearray(open(D + 'spe/%s.bin' % n, 'rb').read())
def build(ea=0xd8d400, only=None, flags=('-O2',), out='live', final=False):
    run(B + 'gcc.exe', '-c', *flags, '-ffunction-sections', '-fno-builtin', '-fno-strict-aliasing', '-Wall', '-o', O + 'out/ov.o', O + 'ov.c'); names = [n for n in P if not only or n in only]; sym = {}; stubs = 0 if final else 128 * len(names)
    asm('head', '.section .head,"ax",@progbits\n.global ov_enter\n.global which\nov_enter: stqd $0,16($1)\n stqd $1,-32($1)\n ai $1,$1,-32\n brsl $0,ov_start\n ai $1,$1,32\n lqd $0,16($1)\n .long %#x\n nop\nwhich: .long 0, 0, 0, 0\n' % br(LSB + 24, 0x4010))
    for k in range(2):
        t = '.section .tab,"a",@progbits\n.balign 128\n.global tags\n.global LINES\n.global boxes\n.global dtag\n.global A\n.global progs\ntags: .space 128\nA: .space 48\nLINES: .long 0, 0, 0, 0\nboxes: .long 0, 0, 0, 0\ndtag: .long 0, 0, 0, 0\n' + ('eb: .space 128\neoff: .long 0, 0, 0, 0\n.global eb\n.global eoff\n' if '-DE160' in flags else '') + 'progs: ' + ' '.join('\n.long r%d-progs' % i for i in range(len(names))) + '\n'; W = {}
        for i, n in enumerate(names):
            q = P[n]; g = image(n); L = [(0x4004, struct.unpack_from('>I', g, 4)[0], br(0x4004, LSB))]; assert L[0][1] >> 25 == 0x21, 'the second word is not a dead ila'
            for pl in q['places']:
                if str(pl[2]) in SKIP or '%x' % pl[0] in SKIP: continue
                a, kind, to = pl[:3]; old = struct.unpack_from('>I', g, a - 0x4000)[0]; z = to if type(to) is int else sym.get(to, a)
                if len(pl) > 3: assert old == brsl(a, pl[3]), '%s %x: %08x is not a call of %x' % (n, a, old, pl[3])
                L.append((a, old, br(a, z) if kind == 'br' else brsl(a, z) if kind == 'brsl' else to))
            assert len({a for a, o, w in L}) == len(L); W[n] = L; E_ = [] if final else L; t += '.balign 16\nr%d: .long %s, %#x, %#x, %#x, %d\n' % (i, ', '.join('%#x' % x for x in q['adr']), q['lines'], IMG[n][0], len(g), len(E_)) + ''.join('.long %#x, %#x\n' % (a, w) for a, o, w in E_)
        asm('tab', t); open(O + 'out/ov.ld', 'w', newline='\n').write('SECTIONS {\n . = %#x; .ov : { *(.head) *(.text.copyq) *(.text.ov_*) *(.text*) . = ALIGN(16); *(.rodata*) *(.data*) . = ALIGN(16); *(.tab) . = ALIGN(128); }\n /DISCARD/ : { *(.comment) *(.note*) }\n}\n' % LSB)
        run(B + 'ld.exe', '-e', 'ov_enter', '-T', O + 'out/ov.ld', '-o', O + 'out/ov.elf', O + 'out/head.o', O + 'out/ov.o', O + 'out/tab.o'); run(B + 'objcopy.exe', '-O', 'binary', '-j', '.ov', O + 'out/ov.elf', O + 'out/ov.bin')
        sym = {l.split()[2]: int(l.split()[0], 16) for l in run(B + 'nm.exe', O + 'out/ov.elf').splitlines() if len(l.split()) == 3}
    b = open(O + 'out/ov.bin', 'rb').read(); b += bytes(-len(b) % 128); assert LSB + len(b) <= LINES, 'too long: %x' % (LSB + len(b)); assert sym['ov_enter'] == LSB and len(b) <= 16384
    J = {'ea': ea, 'size': len(b) + stubs, 'sym': sym, 'prog': {}}; S = b''
    for i, n in enumerate(names):
        if final: J['prog'][n] = {'img': IMG[n][0], 'size': len(image(n)), 'record': IMG[n][1], 'words': W[n], 'nr': i}; continue
        e = ea + stubs
        asm('stub', '.text\n ila $79,%#x\n il $78,0\n wrch $16,$79\n ilhu $77,%#x\n wrch $17,$78\n iohl $77,%#x\n wrch $18,$77\n ila $76,%d\n wrch $19,$76\n il $75,22\n wrch $20,$75\n il $74,0x40\n wrch $21,$74\n ilhu $73,0x40\n wrch $22,$73\n il $72,2\n wrch $23,$72\n ila $70,%#x\n rdch $71,$24\n lqr $69,.+%d\n stqd $69,0($70)\n sync\n .long %#x\n .long 0\n .long %d, 1, 0, 0\n' % (LSB, e >> 16, e & 0xffff, len(b), sym['which'], 96 - 19 * 4, br(0x4000 + 22 * 4, LSB), i))
        run(B + 'objcopy.exe', '-O', 'binary', '-j', '.text', O + 'out/stub.o', O + 'out/stub.bin'); s = open(O + 'out/stub.bin', 'rb').read()[:112]; assert struct.unpack('>4I', s[96:112]) == (i, 1, 0, 0); S += s + bytes(128 - len(s))
        J['prog'][n] = {'stub': ea + 128 * i, 'img': IMG[n][0], 'size': len(image(n)), 'record': IMG[n][1], 'words': W[n]}
    open(O + 'out/%s.bin' % out, 'wb').write(S + b); json.dump(J, open(O + 'out/%s.json' % out, 'w')); return J
def live(ea=0xd8d400, only=None, flags=('-O2',)):
    """live form: every program with a stub and a block of its own, one behind the other"""
    names = [n for n in P if not only or n in only]; T = {'ea': ea, 'prog': {}, 'sym': {}}; R = b''
    for n in names:
        J = build(ea + len(R), [n], flags + (() if n == 'fx_update_portalled' else ('-DNOPORTAL',)) + (('-DE160',) if n == 'fx_update' else ()), 'one'); R += open(O + 'out/one.bin', 'rb').read(); T['prog'].update(J['prog']); T['sym'][n] = J['sym']; T['prog'][n]['sym'] = J['sym']; T['prog'][n]['block'] = J['size'] - 128
        open(O + 'out/%s.dis' % n, 'w').write(run(B + 'objdump.exe', '-d', O + 'out/ov.elf'))
    T['size'] = len(R); open(O + 'out/live.bin', 'wb').write(R); json.dump(T, open(O + 'out/live.json', 'w')); return T
if __name__ == '__main__':
    J = live(); print('%d bytes at %x' % (J['size'], J['ea']))
    for n, q in J['prog'].items(): print('  %-22s stub %x block %x..%x' % (n, q['stub'], LSB, LSB + q['block']), {k: '%x' % v for k, v in q['sym'].items()})
