"""mklit.py: assembles stub.s for the job r_draw_lit. build() -> [[exe address, old word, new word], ..]; the word at 'ref' is "b filt_ref_lit" (a jump of the main processor, shows where lit.bin lies).
image(words, ea, base) -> the changed job program for lit.bin at address ea (test on this PC)"""
import subprocess, os
L = '@BO3@/build/wf2/models/v2/lit/'; S = '/usr/local/ps3dev/spu/bin/spu-'
EXE = 0xb81e80; IMG = '@BO3@/build/spe/r_draw_lit.bin'; AT = 0x1b1f8; END = 0x1b2c8; PUTF = 0x1d968; FIN = 0x1b4b0; FIN0 = 0x1b2c0; KHI = ((EXE + AT & 0xffff0000) - 0x48000000) >> 16 & 0xffff; REF = None
def build():
    global REF
    n = os.path.getsize(L + 'lit.bin'); assert n % 128 == 0 and n <= 16384
    sh = 'cd @BO3_WSL@/build/wf2/models/v2/lit && %sas -o stub.o --defsym KHI=%d --defsym LITN=%d stub.s && %sld -Ttext %#x --defsym LITA=0x24800 --defsym PUTF=%#x --defsym FIN=%#x -e flush -o stub.elf stub.o && %sobjcopy -O binary -j .text stub.elf stub.bin && %sobjdump -d stub.elf > stub.txt && %snm stub.elf > stub.sym' % (S, KHI, n, S, (AT & ~15) + 0x4000, PUTF + 0x4000, FIN + 0x4000, S, S, S)
    r = subprocess.run(['wsl', '-e', 'sh', '-c', sh], capture_output=True, text=True, stdin=subprocess.DEVNULL, env=dict(os.environ, MSYS_NO_PATHCONV='1')); assert r.returncode == 0, r.stdout + r.stderr
    Y = {l.split()[-1]: int(l.split()[0], 16) - 0x4000 for l in open(L + 'stub.sym')}; b = open(L + 'stub.bin', 'rb').read(); b = b[8:8 + Y['hookend'] - Y['flush']]; assert Y['flush'] == AT and Y['hookend'] <= END and len(b) % 4 == 0; d = open(IMG, 'rb').read()
    assert Y['ref'] % 16 == 0 and (EXE + AT) >> 12 == (EXE + END - 1) >> 12, 'two pages'; REF = EXE + Y['ref']; assert REF >> 16 == (EXE + AT) >> 16
    R = [['%x' % (EXE + AT + i), d[AT + i:AT + i + 4].hex(), 'b filt_ref_lit' if AT + i == Y['ref'] else b[i:i + 4].hex()] for i in range(0, len(b), 4) if AT + i == Y['ref'] or b[i:i + 4] != d[AT + i:AT + i + 4]]
    assert d[FIN:FIN + 4].hex() == '4080400d' and Y['fin0'] == FIN0 and 'fin = %#x;' % (FIN0 + 0x4000) in open(L + 'syms.ld').read() and (EXE + FIN) >> 12 == (EXE + AT) >> 12                 # il $13,128 -> br litend
    R.append(['%x' % (EXE + FIN), d[FIN:FIN + 4].hex(), '%08x' % (0x32000000 | ((Y['litend'] - FIN) >> 2 & 0xffff) << 7)]); return R
def image(W, ea, base=None):
    d = bytearray(open(base or IMG, 'rb').read())
    for a, o, w in W:
        v = int(a, 16); i = v - EXE; assert d[i:i + 4].hex() == o, (a, d[i:i + 4].hex(), o)
        if w[0] == 'b' and w[1] == ' ': t = ea + (REF & 0xffff); assert v == REF and 0 < t - v < 0x2000000 and t % 4 == 0; w = '%08x' % (0x48000000 | t - v)
        d[i:i + 4] = bytes.fromhex(w)
    return d
if __name__ == '__main__':
    R = build(); print(len(R), 'words from', R[0][0], 'to', R[-2][0], 'and', R[-1], 'ref %x -> lit.bin + %x' % (REF, REF & 0xffff)); print(open(L + 'stub.txt').read())
