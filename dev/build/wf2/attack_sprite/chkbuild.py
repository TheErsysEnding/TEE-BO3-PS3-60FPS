"""chkbuild.py build ...: does a finished build hold my corrected second form of the sprite borders?  Job image word by word against t2/new.bin, hook 42ff70, machine code of the table maker against my own build of t2/trimtab.c at the same place."""
import sys, os, struct, re; A = sys.argv[1:]; sys.argv = ['x']; os.environ['BUILD'] = A[0]; sys.path[:0] = ['@BO3@/src']; H = '@BO3@/build/wf2/attack_sprite/'
import partlive as pl, json; pl.O = H + 'x/'; NEW = open(H + 't2/new.bin', 'rb').read(); JOB = 0xcf1d00
PL = {int(a, 16): (o, n) for a, o, n in json.load(open(H + 'part2/part.json'))['parts']['trimtab']['places']}
for bn in A:
    E = open('@BO3@/build/%s.elf' % bn, 'rb').read(); S = [struct.unpack_from('>2I6Q', E, struct.unpack_from('>Q', E, 32)[0] + 56 * i) for i in range(struct.unpack_from('>H', E, 56)[0])]
    def rd(a, n): return next(E[o + a - v:o + a - v + n] for t, fl, o, v, p, fs, ms, al in S if t == 1 and v <= a < v + fs)
    w = lambda a: struct.unpack('>I', rd(a, 4))[0]; J = rd(JOB, len(NEW)); bad = [k for k in range(0, len(NEW), 4) if J[k:k + 4] != NEW[k:k + 4]]; print(bn, 'job image: %d bytes, %d words are not those of my tested one' % (len(NEW), len(bad)), [hex(k) for k in bad[:6]])
    miss = [hex(a) for a, (o, n) in PL.items() if ' ' not in n and w(a) != int(n, 16)]; h = w(0x42ff70); to = 0x42ff70 + ((h & 0x3fffffc) - (0x4000000 if h & 0x2000000 else 0)); print('  places of the part that are not written:', len(miss), miss[:4], '| hook 42ff70 %08x -> %x' % (h, to))
    b, sym = pl.build('chk', ['build/wf2/attack_sprite/t2/trimtab.c'], {'TRIMW': 0x2c9b000}, 0xd90000); off = sym['.trim_end'] - 0xd90000; at = to - off
    # the work memory address stands in the code: find it, build again for this place and compare
    for wk in range(0x2c9b000, 0x2c9eb00, 0x80):
        pass
    c = rd(at, len(b)); d = [k for k in range(0, len(b), 4) if b[k:k + 4] != c[k:k + 4]]; lo = {struct.unpack_from('>I', c, k)[0] & 0xffff for k in d}; hi = [hex(x) for x in sorted(lo)][:12]; print('  table maker at %x: %d of %d words differ from a build with another work memory address; low halves there: %s' % (at, len(d), len(b) // 4, hi))
    base = min((x for x in lo), default=0) & ~127; wk = 0x2c90000 + base if base >= 0x8000 else 0x2c90000 + base; best = None
    for wk in range(0x2c9b000, 0x2c9eb00, 16):
        if wk & 0xffff in lo or any((wk & 0xffff) == x & ~15 for x in lo):
            b2, s2 = pl.build('chk', ['build/wf2/attack_sprite/t2/trimtab.c'], {'TRIMW': wk}, at)
            if b2 == c: best = wk; break
    print('  table maker the same machine code with work memory %s; .trim_set %x .trim_check %x' % ('%x' % best if best else 'NOT FOUND', at + sym['.trim_set'] - 0xd90000, at + sym['.trim_check'] - 0xd90000))
