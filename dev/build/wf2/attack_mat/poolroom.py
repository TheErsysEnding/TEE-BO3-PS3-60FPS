"""poolroom.py: how much command memory a picture needs with shadow's front part (START) and the own index lists of ilists, and when shadow's switch (cut_pool) goes off.
G = what the game itself uses (recorded: r20 144000/14c000, fire 17c000/174000, frame2 184000), extra = pieces of the other parts (figure jobs, common draws), want = pieces ilists asks for (43 calm, 51 fire)"""
END = 0x36fb00; NEAR = 0x40000
def settle(G, START, want, ROOM, LIMIT, extra=0):
    own = 0; used = START + G
    for _ in range(50):                                      # b hangs on the picture before: until it stands still
        b = max(0, min(64, ((ROOM - used) >> 14) + own)); cap = 20 * b >> 6, 12 * b >> 6, 4 * b >> 6
        o = min(want, cap[0] + cap[1] + 6 * cap[2]); o = min(o, max(0, (LIMIT - START - G * 9 // 10) >> 14))      # nine tenths of the game's pieces are taken before the last own list
        u = START + G + extra * 0x4000 + o * 0x4000
        if u == used and o == own: break
        used, own = u, o
    return used, own
for START in (0x80000, 0xc0000):
    off = END - NEAR; back = END - NEAR - START - 0x30000
    print('START %x: shadow gives up above %x, comes back below %x' % (START, off, back))
    for name, G, want in (('calm', 0x14c000, 43), ('fire', 0x17c000, 51), ('frame2', 0x184000, 51), ('+5%', 0x198000, 53), ('+10%', 0x1ab000, 56), ('+20%', 0x1d1000, 56), ('+40%', 0x21e000, 56)):
        t = []
        for ROOM in (0x35c000, 0x32c000):
            for extra in (0, 8):
                u, o = settle(G, START, want, ROOM, 0x300000, extra); t.append('%x (%2d own)%s' % (u, o, ' OFF' if u > off else ''))
        print('  %-7s G %x  ROOM 35c000: %-24s with 8 pieces more: %-24s | ROOM 32c000: %-24s %-24s | after giving up %x %s' % ((name, G) + tuple(t) + (G + want * 0x4000, 'stays off' if G + want * 0x4000 > back else 'comes back')))
