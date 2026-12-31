"""mkpiece.py: compiles piece.c, makes the words for the job program and the file for the patch.  build() -> dict(bin, sym, words [(exe address, old, new)], image(work, base image, ea))"""
import subprocess, struct, os, re, sys
D = '@BO3@/build/wf2/fx/lit/pc/dbt/'; EXE = 0xb81e80; IMG = '@BO3@/build/spe/r_draw_lit.bin'; S = '/usr/local/ps3dev/spu/bin/spu-'
def sh(c):
    r = subprocess.run(['wsl', '-e', 'sh', '-c', 'cd @BO3_WSL@/build/wf2/fx/lit/pc/dbt && ' + c], capture_output=True, text=True, env=dict(os.environ, MSYS_NO_PATHCONV='1'), stdin=subprocess.DEVNULL); assert r.returncode == 0, r.stdout + r.stderr
    if r.stderr.strip(): print(r.stderr)
    return r.stdout
br = lambda op, a, t, r=0: op << 23 | ((t - a) >> 2 & 0xffff) << 7 | r          # relative jumps: a, t in the same counting
BR, BRSL, BRNZ, LQR, STQR, BRA = 0x64, 0x66, 0x42, 0x67, 0x47, 0x60
RI7 = lambda op, t, a, b=0: op << 21 | b << 14 | a << 7 | t; IL = lambda t, v: 0x81 << 23 | (v & 0xffff) << 7 | t; ILHU = lambda t, v: 0x82 << 23 | (v & 0xffff) << 7 | t; ILA = lambda t, v: 0x21 << 25 | v << 7 | t; AI = lambda t, a, v: 0x1c << 24 | (v & 0x3ff) << 14 | a << 7 | t; A_ = lambda t, a, b: 0x0c0 << 21 | b << 14 | a << 7 | t
NOP = 0x4020007f; SYNC = 0x00400000
def build():
    sh(f'{S}gcc -c -O2 -Wall -fno-builtin -o piece.o piece.c && {S}as -o glue.o glue.s && {S}ld -T piece.ld -e _start -o piece.elf glue.o piece.o && {S}objcopy -O binary -j .text piece.elf piece.bin && {S}objdump -d piece.elf > piece.txt && {S}nm piece.elf > piece.sym')
    b = open(D + 'piece.bin', 'rb').read(); b += bytes(-len(b) % 128); sym = {l.split()[2]: int(l.split()[0], 16) for l in open(D + 'piece.sym') if len(l.split()) == 3}; assert sym['buf'] + 2304 < 0x3a000 and len(b) == sym['buf'] - 0x34000
    LOAD, REF = 0x17ed4, 0x17f10; KHI = ((EXE + REF & 0xffff0000) - 0x48000000) >> 16 & 0xffff; n = len(b)
    W = {0x17ecc: br(BRSL, 0x17ecc, LOAD, 79), 0x17ed0: br(BR, 0x17ed0, 0x17f14)}
    L = [lambda a: br(LQR, a, 0x331d0 - 0x4000, 78), lambda a: br(LQR, a, REF, 3), lambda a: ILHU(7, KHI), lambda a: IL(4, n), lambda a: ILA(5, 0x34000), lambda a: IL(6, n + 144), lambda a: A_(3, 3, 7), lambda a: br(BRNZ, a, a + 12, 78), lambda a: br(BRSL, a, 0x1d798, 0), lambda a: SYNC, lambda a: br(BR, a, 0x34000 - 0x4000)]
    for i, f in enumerate(L): W[LOAD + 4 * i] = f(LOAD + 4 * i)
    for a in range(LOAD + 4 * len(L), REF, 4): W[a] = NOP if a & 4 == 0 else 0x00200000
    W[REF] = 'b fxl_ref'
    W[0x17330] = br(BRSL, 0x17330, LOAD, 79); W[0x17334] = IL(5, 0); W[0x17454] = br(BRSL, 0x17454, sym['join'] - 0x4000, 79); W[0x174b0] = br(BRSL, 0x174b0, sym['mark'] - 0x4000, 79); W[0x174b4] = AI(77, 81, 8)
    for a in (0x17498, 0x177d0): W[a] = br(BRSL, a, sym['sdraw'] - 0x4000, 0)         # test: the two draws of the function of the sprites
    d = open(IMG, 'rb').read(); old = lambda a: struct.unpack_from('>I', d, a)[0]; assert old(0x174b0) == W[0x174b4] and old(0x17330) == W[0x17334]
    return dict(bin=b, sym=sym, words=[(EXE + a, old(a), w) for a, w in sorted(W.items())], n=n, ref=EXE + REF)
def image(R, ea, work, base=None):
    """the job program with the words, and the piece as it lies at ea in main memory"""
    d = bytearray(base or open(IMG, 'rb').read())
    for a, o, w in R['words']:
        assert struct.unpack_from('>I', d, a - EXE)[0] == o, hex(a)
        if type(w) is str: w = 0x48000000 | (ea + (R['ref'] & 0xffff) - R['ref']) & 0x3fffffc
        struct.pack_into('>I', d, a - EXE, w)
    p = bytearray(R['bin']); struct.pack_into('>I', p, 4, work); return bytes(d), bytes(p)
if __name__ == '__main__':
    R = build(); print('%d bytes' % R['n'], {k: '%x' % v for k, v in R['sym'].items() if k in ('join', 'mark', 'cloud', 'marks', 'buf', 'enter')}, len(R['words']), 'words')
    for a, o, w in R['words']: print('%x %08x -> %s' % (a, o, w if type(w) is str else '%08x' % w))
