"""check_live.py: the job image after the live words / the patch words must be exactly t2/new.bin; prints the addresses of the functions (first form inside the build, second form live)"""
import os, sys, json, struct; os.environ.setdefault('BUILD', 'bo3zm19s'); sys.argv = ['x']; sys.path[:0] = ['@BO3@/src']; H = '@BO3@/build/wf2/attack_sprite/'
import partlive as pl; pl.O = H + 'x/obj/'; NEW = open(H + 't2/new.bin', 'rb').read(); JOB = 0xcf1d00
def image(elf):
    E = open(elf, 'rb').read(); S = [struct.unpack_from('>2I6Q', E, struct.unpack_from('>Q', E, 32)[0] + 56 * i) for i in range(struct.unpack_from('>H', E, 56)[0])]
    return lambda a, n: next(E[o + a - v:o + a - v + n] for t, fl, o, v, p, fs, ms, al in S if t == 1 and v <= a < v + fs)
def syms(src, at): c, s = pl.build('chk', [src], {'TRIMW': 0x2c9e100}, at); return s
for f, elf in (('part.json', '@BO3@/build/patch/zm_all10.elf'), ('live_bo3zmt34s.json', '@BO3@/build/bo3zmt34s.elf'), ('live_bo3zmt34m.json', '@BO3@/build/bo3zmt34m.elf')):
    if not os.path.exists(H + 'part2/' + f): continue
    J = json.load(open(H + 'part2/' + f)); g = image(elf); b = bytearray(g(JOB, len(NEW))); P = J['parts']['trimtab']['places']
    for a, o, n in P[1:]: a = int(a, 16); assert struct.unpack_from('>I', b, a - JOB)[0] == int(o, 16); struct.pack_into('>I', b, a - JOB, int(n, 16))
    s = syms('build/wf2/attack_sprite/t2/trimtab.c', int(J['at'], 16)); print(f, 'job image right' if bytes(b) == NEW else 'JOB IMAGE WRONG', {k: '%x' % s[k] for k in ('.trim_end', '.trim_set', '.trim_check')}, 'code to %x' % (int(J['at'], 16) + 9592), end=' ')
    w = int(P[0][1], 16)
    if w != 0x60000000: t = 0x42ff70 + ((w & 0x3fffffc) ^ 0x2000000) - 0x2000000; q = syms('build/wf2/attack_sprite/t/trimtab.c', 0xd90000); d = t - q['.trim_end']; print('| inside the build:', {k: '%x' % (q[k] + d) for k in ('.trim_end', '.trim_set', '.trim_check')}, 'work memory: see the lis/ori words', g(q['.trim_set'] + d, 24).hex(), end='')
    print()
