"""mkhook.py: assembles hook.s for the drawing jobs. build() -> {job: [[exe address, old word, new word], ..]}; the word at 'ref' is "b filt_ref_<job>", a jump of the main processor that only shows where the filter lies.
image(job, words, ea) -> the changed job program for a filter at address ea (test on this PC)"""
import subprocess, struct, json, sys, os
H = '@BO3@/build/wf2/models/v2/hook/'; S = '/usr/local/ps3dev/spu/bin/spu-'
J = {'depth': dict(exe=0xbc8280, img='@BO3@/build/spe/r_draw_depth.bin', at=0x10d80, put=0x133c8, flag=0x268e0, depth=1, crt=0x12028, fin=0x13d00), 'sm': dict(exe=0xbb4a80, img='@BO3@/build/spe/r_draw_lit_static_model.bin', at=0xe918, put=0x10dc0, flag=0x21250, depth=0, crt=0xf8b8, fin=0x116f8),
     'bsp': dict(exe=0xba2500, img='@BO3@/build/wf2/mem/r_draw_lit_bsp.bin', at=0xd510, put=None, flag=0x1fe70, depth=0, crt=0xe7b8, fin=0x10530)}
def build(names=('depth', 'sm', 'bsp')):
    sh = 'cd @BO3_WSL@/build/wf2/models/v2/hook'
    for n in names:
        j = J[n]; j['khi'] = ((j['exe'] + j['at'] & 0xffff0000) - 0x48000000) >> 16 & 0xffff
        sh += ' && %sas -o %s.o --defsym FLAG=%d --defsym DEPTH=%d --defsym KHI=%d --defsym ODD=%d hook.s && %sld -Ttext %#x --defsym BLOB=0x27020 --defsym PUTF=%#x -e flush -o %s.elf %s.o && %sobjcopy -O binary -j .text %s.elf %s.bin && %sobjdump -d %s.elf > %s.txt && %snm %s.elf > %s.sym' % (S, n, j['flag'], j['depth'], j['khi'], j['at'] >> 3 & 1, S, (j['at'] & ~15) + 0x4000, (j['put'] or 0) + 0x4000, n, n, S, n, n, S, n, n, S, n, n)
    r = subprocess.run(['wsl', '-e', 'sh', '-c', sh], capture_output=True, text=True, stdin=subprocess.DEVNULL, env=dict(os.environ, MSYS_NO_PATHCONV='1')); assert r.returncode == 0, r.stdout + r.stderr
    R = {}
    for n in names:
        SY = {l.split()[-1]: int(l.split()[0], 16) for l in open(H + n + '.sym')}; b = open(H + n + '.bin', 'rb').read(); o = SY['flush'] & 15; b = b[o:o + SY['hookend'] - SY['flush']]; assert SY['flush'] == J[n]['at'] + 0x4000; d = open(J[n]['img'], 'rb').read(); a = J[n]['at']; j = J[n]; assert len(b) <= 216 and len(b) % 4 == 0, (n, len(b)); assert (j['exe'] + a) >> 12 == (j['exe'] + a + len(b) - 1) >> 12, 'two pages'
        ref = SY['ref'] - 0x4000; assert (ref + 0x4000) % 16 == 0; j['ref'] = j['exe'] + ref; assert j['ref'] >> 16 == (j['exe'] + a) >> 16
        R[n] = [['%x' % (j['exe'] + a + i), d[a + i:a + i + 4].hex(), 'b filt_ref_' + n if a + i == ref else b[i:i + 4].hex()] for i in range(0, len(b), 4) if a + i == ref or b[i:i + 4] != d[a + i:a + i + 4]]
    return R
def image(n, W, ea, base=None):
    j = J[n]; d = bytearray(open(base or j['img'], 'rb').read())
    for a, o, w in W:
        v = int(a, 16); i = v - j['exe']; assert d[i:i + 4].hex() == o
        if w[0] == 'b' and w[1] == ' ': t = ea + (j['ref'] & 0xffff); assert v == j['ref'] and 0 < t - v < 0x2000000 and t % 4 == 0; w = '%08x' % (0x48000000 | t - v)
        d[i:i + 4] = bytes.fromhex(w)
    return d
if __name__ == '__main__':
    R = build()
    for n in R: print(n, len(R[n]), 'words from', R[n][0][0], 'ref %x -> filt + %x' % (J[n]['ref'], J[n]['ref'] & 0xffff))
