"""v4prep.py: before order's version 4 is switched on in a running game (attack_order4, 2026-12-31 02:20): puts the return word (20000) behind the empty jump of both command memories, which otherwise only the first
bone job of version 4 writes. Checks first that the command memories lie where they are expected."""
import sys; sys.path.insert(0, '@BO3@/src'); sys.argv = ['x']
import re
from remote import send; from ps3 import *
f = ftp(); a = send(f, 'r32 1b55188 1; r32 1a61908 1; r32 3844407c 1; r32 3884607c 1', 10, 1.5); W = [int(x, 16) for x in re.findall(r'^\s*[0-9a-f]{6,8}:? +([0-9a-f]{8})', a, re.M)]; print(a.strip()[-400:]); print(['%08x' % x for x in W])
assert len(W) >= 4 and W[0] == 0x380d4500 and W[1] == 0x384d6500, 'the command memories lie somewhere else'
assert W[2] in (0, 0x20000) and W[3] in (0, 0x20000), 'the words are used'
a = send(f, 'w32 3844407c 20000; w32 3884607c 20000; wait 200; r32 3844407c 1; r32 3884607c 1; where', 10, 1.5); print(a.strip()[-300:]); assert a.count('00020000') >= 2; f.quit(); print('v4prep OK')
