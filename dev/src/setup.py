"""Creates in the running game a queue that only the helper thread serves, last in line; stores the addresses for phases.py"""
import sys, re, json, time; sys.path.insert(0, '@BO3@/src'); sys.stdout.reconfigure(encoding='utf8', errors='replace')
from ps3 import *; from remote import send
Q1 = 0x2c9f000                                              # free, zeroed memory behind the measuring records in all my builds
def words(a, p): return [int(x, 16) for x in re.search(r'%08x: ([0-9a-f ]+)' % p, a)[1].split()]
f = ftp(); a = send(f, 'r32 ded9f8 1; r32 %x 10' % Q1, 20); W1 = words(a, 0xded9f8)[0] + 0xa0
if words(a, Q1)[0] == Q1: print('Schlange gibt es schon')
else:
    assert not any(words(a, Q1)), 'Speicher nicht leer'
    print(send(f, 'w32 %x %x; scall 9652c8 %x e46498; scall 170c4 %x 2' % (Q1, Q1, Q1 + 8, Q1), 20).strip())
a = send(f, 'r32 %x 10; r32 %x 28' % (Q1, W1), 20); f.quit(); q, w = words(a, Q1), words(a, W1); print('Schlange', ['%x' % x for x in q[:14]]); print('Hilfsthread Maske %x, Schlangen %s' % (w[9], ['%x' % x for x in w[28:36]]))
assert q[0] == Q1 and q[2] and q[13] == 2 and Q1 in w[28:36] and w[9] == 2; json.dump({'last': Q1, 'own': W1 + 0x30}, open('@BO3@/build/setup.json', 'w')); print('bereit')
