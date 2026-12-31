"""look3.py: stop at the cloud draw before anything is written (17ecc): are the numbers of the source state at the same places as on the processor?"""
from jr import *
np.set_printoptions(suppress=True, precision=5, linewidth=200)
AT = 0x17ecc; d = bytearray(open(IMG, 'rb').read()); d[AT:AT + 4] = P32(0x307fff80); n = 'js%x' % AT
if not os.path.exists(H + n + '.img') or 'new' in sys.argv: print(build(n, bytes(d)))
m = Mem(); x = run(m, n, bytes(d), 19, 0x1997400); ls = x.ls; r = lambda n: x.regs[n][0]; w = lambda a, n: ' '.join('%x' % v for v in struct.unpack('>%dI' % n, ls[a:a + 4 * n])); f = lambda a, n: np.frombuffer(ls[a:a + 4 * n], '>f4')
print('regs', ' '.join('%d:%x' % (i, r(i)) for i in (1, *range(80, 94)))); cs = r(85); ss = r(86); st = r(91)
print('ss world\n', f(ss, 16).reshape(4, 4), '\n3072', f(ss + 3072, 4), '6256\n', f(ss + 6256, 16).reshape(4, 4), '6384\n', f(ss + 6384, 16).reshape(4, 4), '7184', f(ss + 7184, 4), w(ss + 7200, 14))
print('streams', w(st, 8)); ctx = struct.unpack('>I', ls[st:st + 4])[0]; print('context', w(ctx, 4)); print('args', w(r(1) + 416, 4)); print('cs+1168', w(cs + 1168, 4)); e = struct.unpack('>I', ls[cs + 1168:cs + 1172])[0]; E = [int(v) for v in m.arr(e, 4)]; print('entry', ['%x' % v for v in E])
p = m.arr(0x30000000 + E[2], 1200); k = int(np.nonzero(p == 0x20000)[0][0]); print('vertex program', k + 1, 'words'); open(H + 'ls_c.bin', 'wb').write(ls)
b = open('@BO3@/logs/snap/fire/mem.bin', 'rb'); q = ls[ss + 6384:ss + 6384 + 64]; big = m.f
for nm, a, l in (('view x proj', ss + 6384, 64), ('eye', ss + 7184, 16), ('world', ss, 48), ('c388', ss + 3072, 16)):
    key = ls[a:a + 16]; hit = []
    for bb, ln, o in m.R:
        blk = m.f[o:o + ln]; pos = 0; raw = None
        for off in range(0, ln, 1 << 24):
            s = blk[off:off + (1 << 24) + 64].tobytes(); i = s.find(key)
            while i >= 0:
                if i < 1 << 24: hit.append(bb + off + i)
                i = s.find(key, i + 1)
    print(nm, 'in main memory at', ['%x' % h for h in hit[:12]], len(hit))
