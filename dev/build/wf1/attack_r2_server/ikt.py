"""ikt.py [file.S] [seed] [n per object] [snap]: 68c7cc against the short way ik_ask from the same state of the memory, all objects of the snapshot (server and client), then every field either of them reads changed at random with the values
at the borders: entity number, flags, client, state (none, of another object, freed), times, type of the entity, player / view word, first call of all. Equal: r3 (64 bits), all memory, kept registers; if the original crashes, the new one has to crash too."""
import sys, os, struct, random, time, collections; D = '@BO3@/build/wf1/attack_r2_server/'; sys.path[:0] = [D]; import seq; from seq import ppcrun, M
def run(src, seed=1, N=3, snap='fire', say=True, stop=0):
    R = random.Random(seed); m = ppcrun.Machine(ppcrun.BASE, snap='@BO3@/logs/snap/' + snap); m.quiet(); m.option('strict', 1); m.thread('server'); m.map(0xd30000, 0x20000); b, sym = seq.build(src, {}, 0xd43000, 'ik'); m.write(0xd43000, b); IK = sym['ik_ask']; m.keep(); O = []
    for e in range(1024):
        for k, a in (('s', m.call(0x5b8b04, e).r3 & M), ('c', m.call(0x5b91c8, e, 0).r3 & M)):
            if a: O.append((k, e, a))
    m.reset(); T = 0x22c7bcc; now = m.r32(T); ST = [x for x in (m.r32(a + 4) for k, e, a in O) if x]; free = [a for a in range(0x40001000, 0x40002000, 0x800)]; m.map(0x40000000, 0x10000); cl = m.r32(0xf373f4); tab = m.r32(0xf373fc); m.keep()
    cnt = collections.Counter(); bad = 0; UND = []
    def wr(a, q): UND.append((a, m.read(a, len(q)))); m.write(a, q)
    def restore():
        for a, q in UND[::-1]: m.write(a, q)
        UND.clear(); m.keep()
    w32 = lambda a, x: wr(a, struct.pack('>I', x & M)); w16 = lambda a, x: wr(a, struct.pack('>H', x & 0xffff)); w8 = lambda a, x: wr(a, bytes([x & 255]))
    def cmp(tag, a):
        nonlocal bad; r = []; regs = {'r%d' % i: R.getrandbits(64) if i in (4, 5, 6, 7, 8, 9, 10, 11, 12) else 0x1111111100000000 | i for i in list(range(4, 13)) + list(range(14, 32))}; regs['cr'] = R.getrandbits(32) & 0x0ff0ffff | 0x02000000
        for f in (0x68c7cc, IK):
            m.reset(); x = m.call(f, a, regs=regs, check=False); r.append((x.stop, x.regs.r[3] if x.ok else x.addr, [(p, n) for p, o, n in m.changed()], x.abi if x.ok else None, x.n))
        cnt[tag + (' short' if r[1][4] < 70 else ' original')] += 1; cnt['answer %s' % (r[0][1] if r[0][0] == 'ret' else 'crash')] += 1
        if r[0][:3] != r[1][:3] or r[1][3]:
            bad += 1
            if say and bad < 6: print('WRONG', tag, hex(a), [(x[0], hex(x[1]), x[3], x[4], [(hex(p), n.hex()) for p, n in x[2]][:4]) for x in r])
        m.reset()
    for k, e, a in O: cmp('as it is, ' + k, a)
    def ok(k, e, a):                                                     # everything in order: the short way must be taken
        s = m.r32(a + 4); return m.call(IK, a, check=False).n < 70 if s else False
    G = [x for x in O if ok(*x)]; m.reset(); cnt['objects that take the short way'] = len(G); R.shuffle(G)
    H = [x for x in O if m.r32(x[2] + 4)]; R.shuffle(H); H = [x for x in H if x[0] == 'c'][:25] + [x for x in H if x[0] == 's'][:15]; free_ = ST[0]
    def order(k, e, a):                                                  # makes an object right for the short way
        s = m.r32(a + 4); w16(a + 148, e + 1); w16(a + 156, (1 if k == 's' else 0) | 8 | R.choice((0, 16))); w8(a + 155, 0); w16(s, m.r32(s) >> 16 | 1); w16(s + 2, e); w8(s + 4, 0); w32(s + 1356, now + 5)
    for k, e, a in H:
        s = m.r32(a + 4); me = k == 'c' and e == m.r32(cl); ent = 0x17bb2e8 + 848 * e if k == 's' else cl + 0x90000 + 6712 if me else tab + 1592 * e; order(k, e, a); w8(ent + (359 if k == 's' else 951), 18); w32(ent + (472 if k == 's' else 672), 3); m.keep(); cnt['made right, short way' if ok(k, e, a) else 'made right, original way'] += 1; restore()
        for t in (1, 18, 0, 2, 17, 19, 255):
            for v in (0, 1, 31, 32, 33, 0x7fffffff, 0x80000000, M): order(k, e, a); w8(ent + (359 if k == 's' else 951), t); w32(ent + (472 if k == 's' else 672), v); m.keep(); cmp('border, ' + k, a); restore()
        if k == 'c':                                                      # which entity does the client take: the player himself, or the one he looks through (flags 2, 4 of the view)
            for fl in (0, 1, 2, 4, 6, 8):
                for ne in (e, e + 1, 0): order(k, e, a); w32(cl + 0x80000 + 60368, fl); w32(cl + 0x80000 + 60336, ne); w8(cl + 0x90000 + 6712 + 951, R.choice((1, 2))); w8(tab + 1592 * e + 951, R.choice((1, 2))); m.keep(); cmp('border view', a); restore()
        for d in (-1, 0, 1): order(k, e, a); w32(s + 1356, now + d); m.keep(); cmp('border time', a); restore()
        for n, h in ((1025, 1024), (0, 0xffff), (0x8000, 0x7fff), (1024, 1023), (1, 0)):                         # the entity behind the last one, made to look right
            e2 = (h ^ 0x8000) - 0x8000; q = (0x17bb2e8 + 848 * e2 if k == 's' else tab + 1592 * e2) & M; order(k, e, a); w16(a + 148, n)
            if m.mapped(q, 1592): w8(q + (359 if k == 's' else 951), 1); w16(s + 2, h)
            m.keep(); cmp('border entity', a); restore()
    for i in range(N * len(O)):
        k, e, a = R.choice(O); s = m.r32(a + 4); L = []
        for _ in range(R.choice((1, 1, 2, 3))):
            z = R.randrange(13); s = m.r32(a + 4); ent = 0x17bb2e8 + 848 * e if k == 's' else tab + 1592 * e
            if z == 0: w16(a + 148, R.choice((0, 1, e + 1, e + 1, 2, 1024, 1025, 0x7fff, 0x8000, 0xffff, R.randrange(1, 1025))))
            elif z == 1: w16(a + 156, R.getrandbits(16))
            elif z == 2: w16(a + 156, m.r32(a + 156) >> 16 ^ (1 << R.choice((0, 3, 4, 7))))
            elif z == 3: w8(a + 155, R.choice((0, 0, 255, 0x80, 1)))
            elif z == 4: w32(a + 4, R.choice([0] + ST[:40] + [R.choice(ST)]))
            elif z == 5 and s: w32(s + 1356, R.choice((now - 1, now, now + 1, 0, 0x7fffffff, 0x80000000, now + 14)))
            elif z == 6: w32(T, R.choice((now, now + 1, now + 16, now + 100, 0, 0x7fffffff, 0x80000000)))
            elif z == 7 and s: w16(s, R.getrandbits(16))
            elif z == 8 and s: w16(s + 2, R.choice((e, e + 1, 0, 0xffff)))
            elif z == 9 and s: w8(s + 4, R.choice((0, 255, 1)))
            elif z == 10: w8(ent + (359 if k == 's' else 951), R.choice((0, 1, 1, 18, 18, 18, 2, 17)))
            elif z == 11: w32(ent + (472 if k == 's' else 672), R.choice((0, 1, 31, 32, 33, 0x7fffffff, 0x80000000, M, 0x5000)))
            elif z == 12: w32(cl + 0x80000 + R.choice((60368, 60336)), R.choice((0, 2, 4, 6, 1, 8, e, e, M)))
        if R.random() < .02: w8(0x2830f38, 0)
        m.keep(); cmp('changed, ' + k, a)
        if i % 20 == 19: restore()
    m.close(); return cnt, bad
if __name__ == '__main__':
    a = sys.argv; t = time.time(); c, bad = run(a[1] if len(a) > 1 else D + 'final/ik.S', int(a[2]) if len(a) > 2 else 1, int(a[3]) if len(a) > 3 else 3, 'r20c' if 'r20c' in a else 'fire'); print('ik', 'WRONG' if bad else 'equal', bad, dict(c), '%.0f s' % (time.time() - t))
