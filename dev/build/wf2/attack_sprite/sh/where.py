"""where.py build ...: where do the SPE programs of the job types lie in this build?  Reads the register calls of the job types (967dec: r3 record, r4 name, r7 image, r8 size) in the main program and looks for fx_draw and fx_draw_sprite_geo; also: do the 17 words of the marks per draw meet the image the game really loads?"""
import struct, sys
def regs(E):
    W = struct.unpack('>%dI' % (0xdc0000 // 4), E[:0xdc0000]); O = []
    for i, w in enumerate(W):
        if w >> 26 == 18 and not w & 2 and w & 1:
            li = w & 0x3fffffc; li -= (li & 0x2000000) << 1
            if 0x10000 + 4 * i + li == 0x967dec:
                r = {}
                for k in range(i - 14, i):
                    v = W[k]; op = v >> 26; rt = v >> 21 & 31; ra = v >> 16 & 31; im = v & 0xffff; s = im - 0x10000 if im & 0x8000 else im
                    if op == 15 and ra == 0: r[rt] = (s << 16) & 0xffffffff
                    elif op in (12, 13, 14) and ra in r: r[rt] = (r[ra] + s) & 0xffffffff
                    elif op == 14 and ra == 0: r[rt] = s & 0xffffffff
                    elif op == 24 and ra in r or op == 24 and rt in r: r[ra] = r[rt] | im
                O.append((0x10000 + 4 * i, r.get(3), r.get(4), r.get(7), r.get(8)))
    return O
cs = lambda E, a: E[a - 0x10000:E.index(b'\0', a - 0x10000)].decode('latin1') if a and 0x10000 < a < 0xdc36cc else '?'
base = None
for b in sys.argv[1:]:
    E = open('@BO3@/%s.elf' % b, 'rb').read(); R = {x[1]: x for x in regs(E)}; base = base or R; mv = [(cs(E, x[2]), x[3], base[k][3]) for k, x in R.items() if k in base and x[3] != base[k][3]]
    print(b, len(R), 'job types | fx_draw %x size %x | sprite_geo %x size %x | shaderpatch %x | other places than in the first file: %d' % (*R[0x1cc59d0][3:5], *R[0x16f94a0][3:5], R[0x1cc5ae8][3], len(mv)), ' '.join('%s %x->%x' % (n, o, a) for n, a, o in mv)[:700])
