"""mktrim.py (second form): assembles trimspe.S (in WSL) and gives the words for the job fx_draw_sprite_geo: places() -> [(address, old, new)], image; run as a program it writes the old and the changed job image old.bin / new.bin"""
import struct, subprocess, sys
D = '@BO3@/build/wf2/attack_sprite/t2/'; JOB, SIZE, AT, END = 0xcf1d00, 35604, 0x2f84, 0x3518
def places(run=True):
    if run:
        r = subprocess.run(['wsl', '-e', 'sh', '-c', 'cd @BO3_WSL@/build/wf2/attack_sprite/t2 && P=/usr/local/ps3dev/spu/bin/spu- && ${P}gcc -c -x assembler-with-cpp trimspe.S -o trimspe.o && ${P}objcopy -O binary -j .text trimspe.o trimspe.bin && ${P}nm trimspe.o'], stdin=subprocess.DEVNULL, capture_output=True, text=True); assert r.returncode == 0, r.stderr
        open(D + 'trimspe.sym', 'w', newline='\n').write(r.stdout)
    n = list(struct.unpack('>%dI' % (len(open(D + 'trimspe.bin', 'rb').read()) // 4), open(D + 'trimspe.bin', 'rb').read()))[1:]       # without the place holder
    b = open('@BO3@/build/patch/zm_all10.elf', 'rb').read()[JOB - 0x10000:JOB - 0x10000 + SIZE]; o = struct.unpack('>%dI' % (SIZE // 4), b)
    assert AT + 4 * len(n) <= END, 'too long: %d words' % len(n)
    P = [(0x2ed0, 0x04000000 | 84 << 7 | 79)] + [(AT + 4 * i, w) for i, w in enumerate(n)]                 # ori $79,$84,0: the context stays in $79
    assert o[0x2ed0 // 4] >> 25 == 0x12 >> 1 and o[0x2f84 // 4] == 0x33000000 | ((0x168 - 0x2f84) // 4 & 0xffff) << 7, ('%08x %08x' % (o[0x2ed0 // 4], o[0x2f84 // 4]))
    # nobody else jumps into the room (its first word is entered from above)
    for i, w in enumerate(o):
        a = 4 * i; op = w >> 23
        if op in (0x64, 0x66, 0x40, 0x42, 0x44, 0x46):
            r = w >> 7 & 0xffff; t = a + 4 * (r - 65536 if r >> 15 else r); assert not (AT < t < END and not AT <= a < END), 'jump into the room from %x to %x (%08x)' % (a, t, w)
    return [(JOB + a, o[a // 4], w) for a, w in P if o[a // 4] != w], b
if __name__ == '__main__':
    P, b = places(); n = bytearray(b)
    for a, o, w in P: struct.pack_into('>I', n, a - JOB, w)
    open(D + 'old.bin', 'wb').write(b); open(D + 'new.bin', 'wb').write(n); print(len(P), 'words change, of', len(open(D + 'trimspe.bin', 'rb').read()) // 4, '; room', (END - AT) // 4, '; first', ['%x %08x %08x' % p for p in P[:3]])
