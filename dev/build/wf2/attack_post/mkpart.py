"""mkpart.py [fz=FORM] [cc=FORM] [cn=FORM] [fx=FORM] [r:fx=8 ...] [-quick | -nocheck]: builds the exchange part of attack_post with other programs.
FORM as in fp/chk.py: file with the program as text or bytes, or module:NAME (for example fx=forms13:FX13), or module:TABLE:start of the key.  Without a FORM the present choice of post is taken (post/part/fixp.S), also its numbers of registers (r:NAME=number changes one).
Every program is checked first (fp/chk.py: equal for all inputs); a wrong one stops the build.  Writes fixp.S, part.json (cube + fixp + join, with the test switch) and final/part.json (without the switch)."""
import sys, struct, json, zlib, os; A = sys.argv[1:]; sys.argv = ['x']; D0 = '@BO3@/build/wf2/attack_post/'; sys.path[:0] = [D0 + 'fp', D0, '@BO3@/build/wf2/post', '@BO3@/src']
import chk, pm
M64 = (1 << 64) - 1; rot = lambda x, n: (x << n | x >> 64 - n) & M64
def sums(b):
    a = c = 0
    for x in struct.unpack('>%dQ' % (len(b) // 8), b): a = rot(a ^ x, 23) * 0x10001b3 & M64; c = rot(c + x & M64, 41) * 0x9e3779b9 & M64
    return a, c
MAT = {'fz': 0x1987148, 'cc': 0x198723c, 'cn': 0x1987244, 'fx': 0x1987140}; ORDER = ('fz', 'cc', 'cn', 'fx')
def authorregs(p='@BO3@/build/wf2/post/part/fixp.S'):
    """numbers of registers that post put into the heads (chosen with measurements)"""
    import re; R = {}
    for l in open(p):
        x = re.match(r'    \.long 0x[0-9a-f]+, 0x[0-9a-f]+, (0x[0-9a-f]+), .*# (fz|cc|cn|fx): ', l)
        if x: R[x[2]] = int(x[1], 16) >> 8 & 255
    return R
SUB = ''
def build(F, check='full', out=None, test=1, R=None):
    """F = {name: bytes}, R = {name: registers for the head}; returns the numbers for the part file"""
    recs = [pm.M(r, None) for r in ('frame1', 'frame2', 'frame3')]; T = []; D = []; at = 64 * 4; sv = 128
    for k, n in enumerate(ORDER):
        place, ln, h0, units, o = chk.PROG[n]; old = [m.rd(place, ln) for m in recs]; assert old[0] == old[1] == old[2], n + ': not the same program in the recordings'; old = old[0]; b = bytes(F[n]); P, size = chk.decode(b); b = b[:size]; ref, z = chk.decode(old); assert z == ln
        E, regs, _ = chk.static(n, P, size, ref); assert not E, (n, E); r0 = h0 >> 8 & 255; need = regs; assert need <= r0, '%s: needs %d registers, the game\'s program only %d (commands that are already in the list would have too few)' % (n, need, r0); regs = max(need, 2, (R or {}).get(n, 0)); assert regs <= 48; h1 = h0 & 0xffff00ff | regs << 8
        if check: ok, t, _ = chk.check(n, b, quick=check == 'quick', quiet=1, tag='mk'); print('%s: %s' % (n, t)); assert ok, n
        num = [0, 0]; q = 0
        for i in P:
            q += 16
            if i['k']:
                v = [struct.unpack('>f', struct.pack('>I', x))[0] for x in i['k']]; q += 16
                if n == 'fx':
                    for j, f in enumerate((.33, 2.)):
                        if abs(v[0] * 960 / f - 1) < 1e-5 and abs(v[1] * 720 / f - 1) < 1e-5: assert not num[j] and abs(v[2] + v[0]) < 1e-12 and abs(v[3] + v[1]) < 1e-12, 'numbers of the picture size: other order'; num[j] = q - 16
                    if not any(num): assert not any(1e-5 < abs(x) < 9e-3 and abs(x - 1 / 512) > 1e-9 for x in v), 'numbers of the picture size not understood'
        if any(num): assert all(num), 'only one of the two numbers of the picture size'
        idv = zlib.crc32(b) & 0xffffffff; mark = 0x7e00 | (idv & 0xff); s = sums(old); assert ln % 16 == 0
        T.append('    .long 0x%x, 0x%08x, 0x%08x, %d, 0x%08x, 0x%08x, 0x%08x, 0x%08x, %d, %d, %d, 0x%04x, 0x%08x, 0x%08x, 0x%04x%04x, 0        # %s: %d instructions instead of %d, %d registers instead of %d (needs %d)' % (MAT[n], h0, h1, ln // 8, s[0] >> 32, s[0] & 0xffffffff, s[1] >> 32, s[1] & 0xffffffff, at, len(b) // 4, sv, mark, ln << 16 | k, idv, num[0], num[1], n, len(P), len(ref), regs, r0, need))
        from fx import text; D.append('# %s\n' % n + '\n'.join('#   ' + x for x in text(b)) + '\n' + '\n'.join('    .long ' + ', '.join('0x%08x' % x for x in struct.unpack_from('>%dI' % min(8, (len(b) - q) // 4), b, q)) for q in range(0, len(b), 32))); at += len(b); sv += ln
    out = out or D0 + SUB + 'fixp.S'; open(out, 'w', newline='\n').write(open(D0 + SUB + 'fixp.in').read() + '\n'.join(T + D) + '\n'); return sv if test else 128
FIXPL = [['3cdcf4', '4800dcb5', 'bl fix_fz'], ['3d5904', '480060a5', 'bl fix_cc'], ['3d5a50', '48005f59', 'bl fix_cn'], ['3d5ccc', '48005cdd', 'bl fix_fx']]
def partfiles(sv):
    """part.json = for tests in the running game (with the switch), final/part.json = for the finished patch (no switch, 128 bytes of work memory for fixp)"""
    fix = lambda t: {'files': ['build/wf2/attack_post/%sfixp.S' % SUB], 'defs': {'FIXW': 'work+0', 'TEST': 1} if t else {'FIXW': 'work+0'}, 'zero': sv if t else 128, 'places': FIXPL}
    cube = {'files': ['build/wf2/attack_post/cube.S'], 'defs': {'CUBEW': 'work+0'}, 'zero': 416, 'places': [['3d488c', '4800711d', 'bl cube_draw']]}
    join = {'files': ['build/wf2/attack_post/join.S'], 'defs': {}, 'places': [['bc9ea4', '7c000d0b', '0f3cb18b'], ['bc9eac', '0922c596', '0822cd16'], ['bc9ed4', '0838078a', '0823c78a']]}
    var = {'0': [], '1': ['cube', 'fixp'], '2': ['cube'], '3': ['fixp'], '4': ['join'], '5': ['cube', 'fixp', 'join']}
    def w(n, d): os.makedirs(os.path.dirname(D0 + SUB + n), exist_ok=True); open(D0 + SUB + n, 'w', newline='\n').write(json.dumps(d, indent=1) + '\n')
    w('part.json', {'note': 'old / new in the running game: fixp: w32 <work of fixp> 1 / 0 (words 0 does NOT bring the game\'s programs back, it only takes the stub away); cube: w32 <work of cube + 4> 1 / 0; join: words 4 / 0', 'at': AT, 'work': WORK, 'parts': {'cube': cube, 'fixp': fix(1), 'join': join}, 'variants': var})
    w('final/part.json', {'note': 'form for the finished patch; join brings nothing on the chip (measured), only about 0.12 ms of SPE time', 'at': AT, 'work': WORK, 'parts': {'cube': cube, 'fixp': fix(0), 'join': join}, 'variants': var})
AT, WORK = 'd3b000', '2c9b600'
if __name__ == '__main__':
    F = chk.frompart('@BO3@/build/wf2/post/part/fixp.S'); R = authorregs(); c = 'quick' if '-quick' in A else None if '-nocheck' in A else 'full'
    for a in A:
        if '=' in a:
            n, f = a.split('=', 1)
            if n[:2] == 'r:': R[n[2:]] = int(f)
            else: F[n] = chk.readform(f, n)
    if '-next' in A: SUB = 'next/'                                                 # -next: new form of fixp.in in the folder next/, nothing else is touched
    print('registers for the heads', R); sv = build(F, c, R=R); partfiles(sv); print('fixp.S and part.json written, work memory of fixp', sv)
