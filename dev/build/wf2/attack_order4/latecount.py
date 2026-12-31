"""(copy of order/latecount.py that understands the words of both forms of version 4) latecount.py [live4] [n]: read only, for the running game with my part on (version 4 built in, or live4 loaded: then with the word live4, it switches the two addresses on before the copy and off again behind it).
How often did the drawing job come too early, so that it had to write a call (= 2 to 4 jumps for the chip) instead of the finished list? Copies n times (3) the command memory of both picture blocks (3.2 MB each time, about 10 s)
while the drawing thread stands still behind a picture, and counts the calls that lead into my table. Works in the running game, with fire, or in a frozen scene (freeze.py 0).
latecount.py file x.bin: only counts in a finished copy (offline)"""
import sys, struct, collections; sys.path.insert(0, '@BO3@/src'); sys.stdout.reconfigure(encoding='utf8', errors='replace'); A = sys.argv[1:]; sys.argv = ['x']
FD = (0x1997400, 0x1a8ac80); HEAD, ITEMS, TABLE, ROOM = 0x36fb00, 0x36fc00, 0x371b00, 0x379b00; CMD = 0x190000
def count(d):
    R = {}; o = 64
    while o + 8 <= len(d): a, n = struct.unpack_from('>2I', d, o); R[a] = d[o + 8:o + 8 + n]; o += 8 + n
    for fd in FD:
        pool = struct.unpack('>I', R[fd + 0xca508])[0]; pic = struct.unpack('>I', R[fd + 0xca60c])[0]; used = struct.unpack('>I', R[fd + 0xda268])[0]
        if pool not in R: print('block %x: other memory place %x' % (fd, pool)); continue
        h = struct.unpack_from('>32I', R[pool + HEAD]); q = R[pool + HEAD][TABLE - HEAD:]; T = struct.unpack('>8192I', q[:0x8000]); io = 0x30000000; lo = pool + TABLE - io
        w = memoryview(R[pool]).cast('B'); W = struct.unpack('>%dI' % (min(used, len(w)) // 4), w[:min(used, len(w)) // 4 * 4]); late = [((x & ~3) - lo) // 4 for x in W if x & 3 == 2 and lo <= x & ~3 < lo + 0x8000]
        fin = [k for k, x in enumerate(T) if x != 0x20000 and x]; none = [k for k in fin if T[k] & 4]
        print('picture %d (block %x): line HEAD list %d, camera %d, state %d, notes %d, taken by extra jobs %d; command memory %x' % (pic, fd, h[0], h[1], h[2], h[3], h[4], used))
        print('   surfaces with a word %d, of them nothing left %d; calls into the table (= drawing job was earlier than the bone job) %d, of them with nothing left %d, words still missing %d' % (len(fin), len(none), len(late), sum(k in set(none) for k in late), sum(T[k] == 0x20000 for k in late)))
        N = []                                                  # which figures are late: number of the note of each late surface
        for k in range(min(h[3], 248)): a, n = struct.unpack_from('>2I', R[pool + HEAD], ITEMS - HEAD + 32 * k); N.append((a, n))
        c = collections.Counter(); S = set(late)
        for k, (a, n) in enumerate(N):
            s = {(a + 36 * i - fd >> 5) for i in range(n)}; c[k] = len(s & S)
        print('   notes with late surfaces:', [(k, v) for k, v in c.items() if v][:40])
if A and A[0] == 'file': count(open(A[1], 'rb').read())
else:
    from remote import send; from ps3 import *; live = 'live4' in A; n = next((int(x) for x in A if x.isdigit()), 3); f = ftp()
    a = send(f, 'r32 %x 1; r32 %x 1' % (FD[0] + 0xca508, FD[1] + 0xca508), 12, 1); import re; P = [int(x, 16) for x in re.findall(r'[0-9a-f]{8}: ([0-9a-f]{8})', a)][:2]; assert len(P) == 2 and all(0x30000000 < p < 0x3a000000 for p in P), a
    # switching live4 in the running game: a picture must never have bone jobs of version 3 and a drawing job of version 4 (attack_order4): return words first, bone jobs first on the way in, drawing job first on the way out, 300 ms between
    on, off = (''.join('w32 %x 20000; ' % (p + HEAD + 0x7c) for p in P) + 'w32 1cc589c d69c00; wait 300; w32 1cc57fc d6cd80; wait 1500; ', '; w32 1cc57fc b81e80; wait 300; w32 1cc589c bde180; wait 300') if live else ('', '')
    r = ' '.join('%x 4 %x 4 %x 4' % (fd + 0xca508, fd + 0xca60c, fd + 0xda268) for fd in FD) + ' ' + ' '.join('%x %x %x %x' % (p, CMD, p + HEAD, TABLE - HEAD + 0x8000) for p in P)
    for i in range(n):
        a = send(f, on + 'snap ' + r + off, 40, 1.5, 3); assert 'snap ok' in a, a[-300:]; d = get(f, T + 'tee_dump.bin'); open('@BO3@/build/wf2/attack_order4/latecount_%d.bin' % i, 'wb').write(d); print('--- copy', i, len(d), 'bytes'); count(d)
    f.quit()
