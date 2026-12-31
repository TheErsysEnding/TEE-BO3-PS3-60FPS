"""t_glow2.py: glow part when the command block is full at every possible place: the block of commands ends n words behind the start of the post-processing, the callback (the game's own way to a new block) is played by python.
The words of all blocks together (jumps followed) must always give either the game's picture (nothing changed) or the changed one: same registers at every draw as in the test before"""
from tall_glow import *
import os, time; STEP = int(os.environ.get('STEP', 1)); T0 = time.time()
for x, o, n in J['parts']['glow']['places']: x = int(x, 16); m.w32(x, 0x48000001 | (sym[n.split()[1]] - x) & 0x3fffffc)
lists(); lists(); B, nb = lists(); DB, RB = play(B); assert len(DB) == 16
cbd = m.r32(c + 12); print('callback descriptor %x -> code %x toc %x' % (cbd, m.r32(cbd), m.r32(cbd + 4))); code_cb = m.r32(cbd); st = {'n': 0, 'at': []}
SEG = 0x30140000; BASE0 = 0x30100000; nwords = len(B) // 4; m.keep()
def newblock(mm):
    r = mm.regs.r; n = r[4] & 0xffffffff; cur = m.r32(c + 8); st['n'] += 1; st['at'].append(cur); nb = SEG + 0x8000 * st['n']; m.w32(cur, 0x20000000 | (nb - 0x30000000)); m.w32(c, nb, nb + 0x7ff0, nb); return 0
m.hook(code_cb, py=newblock)
def follow(p, end):
    """all words from p to end, jumps to the next block followed; whole blocks are read at once"""
    o = bytearray(); k = 0; blk = [(BASE0, 4 * (nwords + 200))] + [(SEG + 0x8000 * (i + 1), 0x7ff0) for i in range(st['n'])]; mem = [(a, m.read(a, n)) for a, n in blk[:-1]] ; a = blk[-1][0]; mem.append((a, m.read(a, max(4, end - a if a <= end < a + 0x8000 or len(blk) == 1 else 4))))
    def w32(q):
        for a, d in mem:
            if a <= q < a + len(d): return struct.unpack_from('>I', d, q - a)[0], d, q - a
        raise ValueError(hex(q))
    while p != end:
        w, d, i = w32(p)
        if w == 0x20000000 | (p - 0x30000000): o += struct.pack('>I', w); p += 4; continue          # 'wait here': an SPE job puts something else there later
        if w & 0xe0000003 == 0x20000000: p = 0x30000000 + (w & 0x1ffffffc); k += 1; assert k < 50, (st['n'], [hex(x) for x in st['at'][:6]], hex(end), hex(p)); continue
        n = w >> 18 & 2047 if not w & 3 else 0; o += d[i:i + 4 + 4 * n]; p += 4 + 4 * n
    return bytes(o), k
res = {}; bad = 0; tot = 0
for cut in list(range(nwords - 1400, nwords + 60, STEP)):
    if cut < 40: continue
    m.reset(); st['n'] = 0; st['at'] = []; m.w32(c, BASE0, BASE0 + 4 * cut, BASE0); w0 = m.r32(wk, 9); r = m.call(0x3d5ae0, vp); assert not r.abi; L, k = follow(BASE0, m.r32(c + 8)); w1 = m.r32(wk, 9); D, R = play(L); tot += 1
    ref_ = DB if len(D) == 16 else DA; ok = len(D) in (15, 16)
    # the possible pictures: extra pass or not, colour correction changed or not
    if ok:
        rest = D[:11] + D[12:] if len(D) == 16 else D; chg = rest[12][0][0x8e4] == 0x31dc701; kind = (len(D), chg, k)
        res[kind] = res.get(kind, 0) + 1
        if len(D) == 16:
            d = diff(DB[11][0], D[11][0]); ok &= not [q for q in d if q not in (0x1680, 0x16a0)] and [x[1] for x in D[11][1]] == [x[1] for x in DB[11][1]]
        want = DB[13] if chg else DA[12]; d = diff(want[0], rest[12][0]); ig = {0x1680, 0x16a0, 0x370, 0x1a60, 0x1a64, 0x1a68, 0x1a70, 0x1a74, 0x1a78, 0x184c}; dd = [q for q in d if q not in ig]; ok &= not dd and [x[1] for x in rest[12][1]] == [x[1] for x in want[1]]
        for i in range(15):
            if i == 12: continue
            d = {q: v for q, v in diff(DA[i][0], rest[i][0]).items() if q not in ig and q != 0x181c}; ok &= not d
        if chg and len(D) != 16: ok = False
    if not ok: bad += 1; print('cut', cut, 'draws', len(D), 'blocks', k)
    if bad > 3 or time.time() - T0 > 240: break
print('%d places of the end of the block tried, wrong: %d; (draws, colour correction changed, new blocks): times' % (tot, bad), res); m.close()
