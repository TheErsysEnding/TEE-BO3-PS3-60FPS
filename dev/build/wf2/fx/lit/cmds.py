"""cmds.py: the commands the original job writes around a cloud draw"""
from jr import *
m = Mem(); img = open(IMG, 'rb').read(); x = run(m, 'jo', img, 19, 0x1997400); O = follow(x)
k = [i for i, (a, w, V) in enumerate(O) if type(w) is int and w & 0xfffc == 0x1824 and len(V) == 24]
print(len(k), 'cloud draws')
for i in k[:2]:
    for a, w, V in O[i - 14:i + 5]: print('%x %s %s' % (a, w if type(w) is str else '%x' % w, ' '.join('%x' % v for v in V[:6])), len(V))
    print()
