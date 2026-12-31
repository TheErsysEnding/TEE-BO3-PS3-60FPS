"""t_rand.py [pictures] [seed]: random sequences of pictures.  The test keeps its own book: what does every map in the chip show (things with their places, lamp, state of the textures and meshes, complete or cut short)?
A map that is kept must show exactly what stands in the light in this picture (bones: within the border).  Textures, meshes and programs that change without a change in the lists of things may be late; the test measures how late.
Events: things move, come back to an old place, creep; things appear and vanish; lamps turn, are switched off and on; command memory full (no list, list cut short); lists of the last picture in use again; job of this picture finished or not;
pictures left out, the same picture twice, the switch"""
from world import *
from t_fix import ents
import world, random, collections
N = int(sys.argv[1]) if len(sys.argv) > 1 else 3000; SEED = int(sys.argv[2]) if len(sys.argv) > 2 else 1; CALM = len(sys.argv) > 3 and sys.argv[3] == 'calm'; SNAPS = ('r20', 'fire') if len(sys.argv) < 5 else sys.argv[4].split(',')
def run(sn, N, seed, mode):
    w = World(sn); m = w.m; rnd = random.Random(seed); E = ents(w); mov = [e for e in E if e[0] == 5]; fix = [e for e in E if e[0] in (0, 3)]; B7 = [e for e in E if e[0] == 7]; w.fresh(mode)
    base = {}; app = [dict(), dict()]; ver = collections.Counter(); bone = 0.; lamps = 4; miss = [0] * 4; asset = [0] * 4; ring = [0] * 4; err = []; late = [0] * 4; worst = [0] * 4; short = [0] * 4; sworst = 0; stat = collections.Counter()
    L7 = B7[0][2]; off = [m.r32(x) for x in B7[0][1]]; row = lambda q, x: w.b[q].pool + 0x379b08 + off[q] // 8 * 9 + (x >> 3) * 144 + 8 + (x & 7) * 16; nb = m.r32(B7[0][1][0] + 12) >> 16; vis = [x for x in range(3 * nb) if any(v << 1 & 0xffffffff for v in m.r32(row(0, x), 3))]; rows = [vis[0], vis[len(vis) // 2], vis[-1]]
    # places in the finished lists: a picture address, a pixel program, and the jump from the first piece of memory to the second one
    spot = []
    for b in w.b:
        S = []
        for h in b.heads:
            a = h + 128; tex = fp = jump = 0
            while True:
                x = m.r32(a)
                if x & 0xe0000003 == 0x20000000:
                    t = 0x30000000 + (x & 0x1ffffffc)
                    if t == h + 16: break
                    jump = jump or a; a = t; continue
                if x & 3 == 2 or not x: a += 4; continue
                if x & 0xfffc in (0x1a00, 0x1680) and not tex: tex = a + 4
                if x & 0xfffc == 0x8e4 and not fp: fp = a + 4
                a += 4 + 4 * (x >> 18 & 0x7ff)
            S.append((tex, fp, jump))
        spot.append(S)
    old = lambda a: base.setdefault(a, m.r32(a))
    # the thing that can leave the light of lamp i: its key stands at the end of the list of things in both blocks
    gone = []
    for i in range(4):
        j = rnd.choice([j for j, e in enumerate(mov) if i in e[2]]); gone.append(j)
        for q, b in enumerate(w.b):
            k, K = w.keys(b, i); z = [x for x, (h, l) in enumerate(K) if h >> 20 & 15 == 5 and b.d + 4 * (l & 0xffff) == mov[j][1][q]][0]; K.append(K.pop(z)); m.write(k, b''.join(struct.pack('>2I', *x) for x in K))
    shows = [None] * 4                  # map: (content, bones, asset, ring, complete)
    def content(i): return (tuple(ver[('t', j)] for j, e in enumerate(mov) if i in e[2] and not (miss[i] and j == gone[i])), tuple(ver[('f', j)] for j, e in enumerate(fix) if i in e[2]), ver[('l', i)], miss[i])
    for step in range(N):
        r = rnd.random()
        for _ in range((rnd.random() < .05) if CALM else rnd.choice((0, 0, 0, 0, 0, 0, 1, 1, 2))):
            k = rnd.random()
            if k < .35: ver[('t', rnd.randrange(len(mov)))] = rnd.randrange(4)
            elif k < .45: ver[('f', rnd.randrange(len(fix)))] = rnd.randrange(3)
            elif k < .55: ver[('l', rnd.randrange(4))] = rnd.randrange(3)
            elif k < .65: miss[rnd.randrange(4)] ^= 1
            elif k < .80: bone = rnd.choice((0., .5, 1.))
            elif k < .84: lamps = rnd.choice((4, 4, 4, 3, 2, 1))
            elif k < .92: asset[rnd.randrange(4)] = rnd.randrange(3)
            elif k < .94:
                if not CALM or rnd.random() < .2: ring[rnd.randrange(4)] ^= 1
                else: ring = [0] * 4
            else: ver[('t', 0)] = 0
        if rnd.random() < (.02 if CALM else .15): bone += rnd.uniform(-.003, .003)
        P = w.P + 1; g = rnd.random()
        if g < (.0005 if CALM else .004): P += rnd.randrange(1, 5); stat['pictures left out'] += 1
        elif g < (.001 if CALM else .008): P -= 1; stat['same picture twice'] += 1
        b = w.block(P); q = P & 1; b_ = app[q]
        new = {}
        for j, e in enumerate(mov): new[('t', j)] = ver[('t', j)]
        for j, e in enumerate(fix): new[('f', j)] = ver[('f', j)]
        for i in range(4): new[('l', i)] = ver[('l', i)]; new[('m', i)] = miss[i]; new[('a', i)] = asset[i]; new[('r', i)] = ring[i]
        new['b'] = bone; new['n'] = lamps
        for k, v in new.items():
            if b_.get(k, 0 if k != 'n' else 4) == v: continue
            b_[k] = v
            if k == 'b':
                for x in rows: a = row(q, x) + 12; m.wf(a, struct.unpack('>f', struct.pack('>I', old(a)))[0] + v)
            elif k == 'n': m.w32(b.d + 0xf1130, v)
            elif k[0] == 't': e = mov[k[1]]; c = -16 - struct.unpack('>i', m.read(e[1][q], 4))[0]; a = e[1][q] + 36 + 36 * ((k[1] * 7 + v) % c if v else 0); [m.w32(e[1][q] + 36 + 36 * z + 20, old(e[1][q] + 36 + 36 * z + 20)) for z in range(c)]; m.w32(a + 20, old(a + 20) + 0x100 * v)
            elif k[0] == 'f': e = fix[k[1]]; a = e[1][q] + 4 + 4 * (e[0] == 3); m.w32(a, old(a) + (v << 16))
            elif k[0] == 'l': a = b.d + 0xf1140 + 464 * k[1] + 0x44; m.w32(a, old(a) + v)
            elif k[0] == 'm': a = b.I + 48 * (25 + k[1]) + 4; m.w32(a, old(a) - v)
            elif k[0] == 'a': a = spot[q][k[1]][0]; m.w32(a, old(a) + 0x100 * v)
            elif k[0] == 'r': a = spot[q][k[1]][1]; m.w32(a, 0x0dfa4001 if v else old(a))
        full = rnd.random() < (.01 if CALM else .05); cut = [0] * 4
        for i in range(4):
            if full: cut[i] = rnd.choice((0, 1, 2 if spot[q][i][2] else 1)); stat[('list complete although the memory was full', 'no list', 'list cut short')[cut[i]]] += 1
            m.w32(b.recs + 48 * (25 + i) + 20, 0 if cut[i] == 1 else b.heads[i]); jp = spot[q][i][2]
            if jp: m.w32(jp, 0x20000000 | (b.heads[i] + 16 - 0x30000000) if cut[i] == 2 else old(jp))
        if g > (.9998 if CALM else .996): m.w32(WK, 0); stat['switch off'] += 1
        elif g > .99: m.w32(WK, mode)
        other = rnd.choice(('begun',) * (30 if CALM else 6) + ('old', 'gone')); mine = rnd.random() < .4; x = w.pic(P, other=other, mine=mine, full=full)
        for i in range(lamps):
            c = content(i); drawn = i in x or ('no list' in [y[0] for y in x if isinstance(y, tuple)] and cut[i] == 1 and False)
            if cut[i] == 1:
                # no list: the game draws nothing.  When the part says 'draw', nothing happens; the map stays as it is
                stat['pictures without a list'] += 1; continue
            if drawn: shows[i] = (c, bone if i in L7 else 0., asset[i], ring[i] and P, cut[i] != 2); stat['drawn'] += 1; late[i] = short[i] = 0; continue
            stat['kept'] += 1; s = shows[i]
            if s is None or s[0] != c or (i in L7 and abs(s[1] - bone) > .0041): err.append((step, P, i, 'OLD PICTURE' if s else 'never drawn', w.slot(i)[:8], (s[0], c) if s else None, (s[1], bone) if s else None))
            elif not s[4]: short[i] += 1; sworst = max(sworst, short[i]); stat['kept although cut short'] += 1
            if s and (s[2] != asset[i] or ring[i]): late[i] += 1; worst[i] = max(worst[i], late[i])
            else: late[i] = 0
        if len(err) > 5: break
    say(not err and max(worst) <= 70, sn, 'mode', mode, 'seed', seed, '%d pictures:' % (step + 1), {k: v for k, v in sorted(stat.items(), key=str)}, '\n        | textures, meshes, programs late by at most', worst, 'pictures; list cut short shown at most', sworst, 'pictures longer; counters', [w.m.r32(WK + 32 + SL * i + 48, 4) for i in range(4)] if ZERO > 3900 else '', 'lists read', w.words()[6], 'comparisons', w.words()[5])
    for e in err[:4]: print('      ', e)
    m.close(); return not err
if __name__ == '__main__':
    for sn in SNAPS:
        for mode in (2, 1): run(sn, N, SEED, mode)
    print('ALL RIGHT' if not world.bad else 'WRONG: %d' % world.bad)
