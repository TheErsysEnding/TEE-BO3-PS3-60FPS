"""bank_test.py: offline check of c/bank.S with the PPE interpreter and the memory of the running game (r20c)"""
import sys, struct; sys.path.insert(0, '@BO3@/src/ppc'); import ppcrun
m = ppcrun.Machine(ppcrun.BASE, snap='@BO3@/logs/snap/r20c'); code = open('@BO3@/build/wf2/mem/c/bank.bin', 'rb').read(); PAR = 0x39273000; CTL = 0x50000000; L = []; ready = [3]
n = struct.unpack('>%dI' % (len(code) // 4), code); nap = 0xd40000 + 4 * [i for i, w in enumerate(n) if w == 0x44000002][0] - 8; ctx = struct.unpack('>I', m.read(0x2c7dd80, 4))[0]; cur0 = m.read(ctx, 16); print('context %x' % ctx, cur0.hex(' ', 4), ' nap at %x' % nap)
def note(name, k):
    def f(m): L.append((name,) + tuple(int(m.regs.r[i]) & 0xffffffff for i in range(3, 3 + k))); return 0
    return f
def setref(m): L.append(('SetReference',) + tuple(int(m.regs.r[i]) & 0xffffffff for i in (3, 4))); return 0
def napf(m):
    ready[0] -= 1
    if ready[0] == 0: m.write(CTL + 8, struct.pack('>I', struct.unpack('>I', cur0[8:12])[0] | 1))
    return 0
def go(words, r):
    global L
    m.reset(); L.clear(); ready[0] = r; m.write(0xd40000, code); m.write(PAR, struct.pack('>%dI' % len(words), *words)); m.map(CTL, 0x1000) if go.first else None; go.first = 0; m.write(CTL, bytes(16)); m.write(0x19874e4, struct.pack('>I', CTL))
    m.hook(0x9084a8, py=setref); m.hook(0x9083d0, py=note('Flush', 1)); m.hook(0xa3a034, py=note('SetTileInfo', 8)); m.hook(0xa39df4, py=note('BindTile', 1)); m.hook(nap, py=napf); m.hook(0x3c5ec4, py=note('picture start', 1))
    q = m.call(0xd40000, 0x1a8ac80); w = struct.unpack('>4I', m.read(PAR, 16)); print('  end', q.why if hasattr(q, 'why') else '', 'state %d result %x pictures %d waits %d' % w); [print('    ', x[0], ' '.join('%x' % v for v in x[1:])) for x in L]
    other = [hex(a[0]) for a in m.changed() if not (PAR <= a[0] < PAR + 256 or 0xd40000 <= a[0] < 0xd40400 or CTL <= a[0] < CTL + 64 or a[0] == 0x19874e4)]; print('     other memory changed (stack aside):', other[:8], len(other))
go.first = 1
E = lambda i, c, b, t: i << 28 | c << 24 | b << 20 | t
G = [E(6, 0, 0, 0), E(9, 0, 0, 0), E(10, 0, 0, 0), E(11, 10, 1, 0), E(14, 0, 3, 0x115)]
print('nothing to do:'); go([0, 0, 0, 0] + G + [0xffffffff], 3); print('the values of the game:'); go([1, 0, 0, 0] + G + [0xffffffff], 3); print('chip does not get ready:'); go([1, 0, 0, 0] + G + [0xffffffff], -1)
