import sys; from phase import *
P = [(0x16e2d0,'physics A'),(0x1f37c,'wait 1'),(0x1f380,'physics B'),(0x20b28,'wait 2'),(0x20b2c,'physics C'),(0x16e2d8,'6f0ee0'),(0x16e2e0,'conditions'),(0x16e50c,'1d8bf8'),(0x16e51c,'16b5fc'),(0x16e524,'1707b8'),(0x16e530,'1664e0'),(0x16e538,'f9228'),(0x16e588,'bc9f8'),(0x16e5ac,'c4e58'),(0x16e5b4,'4197d0'),
     (0x16e5fc,'91d0c'),(0x16e61c,'7918c8'),(0x16e624,'14d598'),(0x16e6ac,'14d240'),(0x16e6e4,'1ca6c0'),(0x16e71c,'166718'),(0x16e720,'c8dbc'),(0x16e728,'16b608'),(0x16e79c,'f8438'),(0x16e7a8,'anim'),(0x16e7b0,'65344c'),(0x16e7b8,'17d268'),(0x16e7c4,'96d90'),(0xe48d0,'e48d0 start'),(0xe4c04,'loop 1'),(0xe4e58,'own list')]
if __name__ == '__main__':
    m, L, N, r = run(sys.argv[1], P, 0xe5080); st = m.regs.r[1] if hasattr(m, 'regs') else 0
    print('sp %x' % (r.regs.r[1] & 0xffffffff)); a = 4 * L['a'].astype(np.int64); c = collections.Counter(int(x) >> 16 for x in a); print('regions', [('%x' % k, v) for k, v in c.most_common(40)])
    np.save('p1_%s.npy' % sys.argv[1], L)
    for i, n in enumerate(N):
        q = L[L['ph'] == i + 1]; print('%2d %-12s read %6d written %6d words' % (i, n, (q['mr'] > 0).sum(), (q['mw'] > 0).sum()))
    m.close()
