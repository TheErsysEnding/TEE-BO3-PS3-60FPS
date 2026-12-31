"""Who calls these functions (bl/b) and who holds their address: callers.py addr ..."""
import sys, struct; sys.path.insert(0, '@BO3@/src'); from xref import W, B, D
from strref import own
for t in sys.argv[1:]:
    t = int(t, 16); L = []
    for i, w in enumerate(W):
        if w >> 26 == 18 and not w & 2:
            d = w & 0x3fffffc; d -= (d & 0x2000000) << 1
            if B + i * 4 + d == t: L.append(('bl' if w & 1 else 'b', B + i * 4))
    print('%x:' % t, ' '.join('%s %x (in %x)' % (k, a, own(a) or 0) for k, a in L)); k = struct.pack('>I', t); i = D.find(k)
    while i >= 0:
        if i % 4 == 0: print('  Wort in der Datei bei %x (Adresse %x)' % (i, i + 0x10000 if i < 0xdb36cc else 0xdd0000 + i - 0xdc0000))
        i = D.find(k, i + 1)
