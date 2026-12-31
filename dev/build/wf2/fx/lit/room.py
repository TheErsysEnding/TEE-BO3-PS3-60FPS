"""room.py: which words of the program r_draw_lit do the builds change; deepest stack of the job for the lists 19 and 14"""
from jr import *
o = open(IMG, 'rb').read()
for n in ('zm_t34s', 'zm_t35s'):
    f = open('@BO3@/build/patch/%s.elf' % n, 'rb'); f.seek(EXE - 0x10000); d = f.read(len(o)); L = [i for i in range(0, len(o), 4) if o[i:i + 4] != d[i:i + 4]]; R = []
    for i in L:
        if R and i - R[-1][1] <= 16: R[-1][1] = i
        else: R.append([i, i])
    print(n, len(L), 'changed words:', ' '.join('%x..%x' % (x, y + 4) for x, y in R)); f.close()
m = Mem(); s = msim.Script(); s.d(0, 0x40000); O, t, rc = msim.run('jo', [('-', 0x03f00000, 0x1000, 0)], s, 'r_start'); st = np.frombuffer(O[0][2], np.uint8)
for k in (19, 14):
    x = run(m, 'jo', o, k); z = np.frombuffer(x.ls, np.uint8); d = np.nonzero(z != st)[0]; d = d[d >= 0x4000 + len(o)]; R = []
    for i in d:
        if R and i - R[-1][1] <= 256: R[-1][1] = int(i)
        else: R.append([int(i), int(i)])
    print('list', k, 'changed behind the program:', ' '.join('%x..%x' % (p, q + 1) for p, q in R))
