"""build.py: assembles copy.S for 5900 -> words of the image, checks that the area is dead, runs the comparison program in the interpreter"""
import sys, struct, subprocess, json, re; sys.path[:0] = ['@BO3@/build/wf1/spe_draw/sim', '@BO3@/build/wf1/spe_draw']
BIN = '@SDK@/cell/host-win32/spu/bin/spu-lv2-'; H = '@BO3@/build/wf1/spe_draw/shpatch/'; IMG = 0xbe8680
def run(*a):
    r = subprocess.run(a, capture_output=True, text=True); assert r.returncode == 0, r.stdout[-2000:] + r.stderr[-2000:]
    return r.stdout
def asm(src, at, **sym):
    o = H + src.rsplit('.', 1)[0]; run(BIN + 'as.exe', '-o', o + '.o', H + src); run(BIN + 'ld.exe', '-e', '_start', '-Ttext', hex(at), *[x for k, v in sym.items() for x in ('--defsym', '%s=%#x' % (k, v))], '-o', o + '.elf', o + '.o'); run(BIN + 'objcopy.exe', '-O', 'binary', '-j', '.text', o + '.elf', o + '.bin'); b = open(o + '.bin', 'rb').read(); return b + bytes(-len(b) % 4)
def br(a, t, op=0x32000000): return op | ((t - a) >> 2 & 0xffff) << 7
def words():
    b = asm('copy.S', 0x5900, a4104=0x4104); assert len(b) <= 0x1fc, len(b); old = open('@BO3@/build/wf1/spe_draw/spe/r_shaderpatch_ps3.bin', 'rb').read(); W = {}
    for i in range(0, len(b), 4): W[0x5900 + i] = struct.unpack_from('>I', b, i)[0]
    W[0x4100] = br(0x4100, 0x5900); return {a: (struct.unpack_from('>I', old, a - 0x4000)[0], w) for a, w in W.items()}
if __name__ == '__main__':
    W = words(); print(len(W), 'words'); L = open('@BO3@/build/wf1/spe_draw/spe/r_shaderpatch_ps3.s').read().splitlines()
    for l in L:                                                                  # nobody jumps into the dead function and nobody knows its address
        a = int(l.split(':')[0], 16); t = l.split(None, 2)[-1] if len(l.split()) > 2 else ''
        for x in re.findall(r'0x([0-9a-f]{4,5})\b', t):
            if 0x5900 <= int(x, 16) < 0x5b00 and not 0x5900 <= a < 0x5b00: print('REFERENCE', l)
        m = re.search(r'\bila\s+r\d+,(\d+)$', t)
        if m and 0x5900 <= int(m[1]) < 0x5b00: print('CONSTANT', l)
    img = open('@BO3@/build/wf1/spe_draw/spe/r_shaderpatch_ps3.bin', 'rb').read(); print('data words with such an address', [hex(0x4000 + i) for i in range(0, len(img), 4) if 0x5900 <= struct.unpack_from('>I', img, i)[0] < 0x5b00])
    # comparison program
    s = open(H + 'copy.S').read().replace('_start', 'newcopy').replace('_end', 'newend'); open(H + 'newc.S', 'w', newline='\n').write(s)
    run(BIN + 'as.exe', '-o', H + 'newc.o', H + 'newc.S'); run(BIN + 'as.exe', '-o', H + 'cts.o', H + 'ctest.S'); run(BIN + 'gcc.exe', '-O2', '-c', '-o', H + 'ctc.o', H + 'ctest.c')
    open(H + 'ct.ld', 'w', newline='\n').write('SECTIONS { . = 0x4000; .text : { *(.init) *(.text*) *(.rodata*) *(.data*) } .bss : { *(.bss*) *(COMMON) } }\n'); run(BIN + 'ld.exe', '-T', H + 'ct.ld', '-e', '_start', '-o', H + 'ct.elf', H + 'cts.o', H + 'newc.o', H + 'ctc.o'); run(BIN + 'objcopy.exe', '-O', 'binary', H + 'ct.elf', H + 'ct.bin'); b = open(H + 'ct.bin', 'rb').read()
    from sim import *
    m = ppcrun.Machine(T35); m.map(JOBAT, 0x10000); m.map(0x42000000, 0x10000); m.write(0x42000000, b); m.plugin(D + 'sim/spu.c'); m.hook(SPUCALL, c='spu_job'); m.hook(SPUOPT, c='spu_opt'); r = m.call(SPUCALL, 0x42000000, len(b) + 127 & ~127, JOBAT, 0, JOBAT + 0x2000, 0, 0, 0); print('comparison program: r3 = %x (low half 1234 = ran to the end, high half = number of differences)' % r.r3, 'instructions', struct.unpack('>10Q', m.read(JOBAT + 0x2000, 80))[1])
    json.dump({'%x' % a: ['%08x' % o, '%08x' % n] for a, (o, n) in sorted(W.items())}, open(H + 'copy_words.json', 'w', newline='\n'), indent=0)
