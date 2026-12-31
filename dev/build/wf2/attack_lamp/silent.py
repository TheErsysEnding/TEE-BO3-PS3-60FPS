"""silent.py snap list: words whose change changes the commands of the finished list, but not the sum of the part: what are they?"""
import sys, collections
s, L = sys.argv[1], sys.argv[2]; d = 0x1997400
def region(a):
    if 0x1997400 <= a < 0x1997400 + 0xf3880:
        o = a - 0x1997400
        return 'block: lamp record +%x' % ((o - 0xf1140) % 464) if 0xf1140 <= o < 0xf1140 + 464 * 8 else 'block: eye' if 0x85100 <= o < 0x85110 else 'block: list record, word %d' % ((o - 0xda2d0 - 128) % 48 // 4) if 0xda350 <= o < 0xda350 + 48 * 32 else 'block: things with entries +%x..' % (o & ~0xfff) if o < 0x8b000 else 'block +%x' % o
    if 0x1b8d000 <= a < 0x1b8e000: return 'list table, list %d word %d' % ((a - 0x1b8d4b0) // 48, (a - 0x1b8d4b0) % 48 // 4)
    if 0x1b8b000 <= a < 0x1b8d000: return 'constant table 1b8bed0 +%x (c%d)' % (a - 0x1b8bed0, (a - 0x1b8bed0) // 16)
    if a >= 0x384d6500 and a < 0x384d6500 + 0x402000: return 'command memory +%x' % (a - 0x384d6500)
    if a >= 0x30000000: return 'asset memory'
    return 'program data %x' % (a & ~0xff)
C = collections.OrderedDict()
for l in open('dep/sig_%s_%s.txt' % (s, L)):
    q = l.split(); a = int(q[0], 16); diff, seen, sil = (int(q[i], 16) for i in (4, 6, 8))
    if sil: C.setdefault((region(a), 'none seen' if not seen else 'some seen'), []).append((a, q[1], q[2], '%x/%x' % (diff, sil)))
for k, x in C.items(): print('%-48s %-9s %4d  %s' % (k[0], k[1], len(x), ' '.join('%x:%s>%s(%s)' % y for y in x[:4])))
