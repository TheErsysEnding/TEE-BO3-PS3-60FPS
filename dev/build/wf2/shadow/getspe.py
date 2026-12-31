"""getspe.py: the game's SPE programs around the shadow maps, out of the executable into build/wf2/shadow/spe (stays on this PC)"""
import sys, os; sys.path.insert(0, '@BO3@/src'); W = sys.argv[1:]; sys.argv = ['x']
from spemods import *
D = '@BO3@/build/wf2/shadow/spe/'; os.makedirs(D, exist_ok=True)
for n, t, p, s, z, rec, c in mods():
    if s and (n in W or not W): open(D + n + '.bin', 'wb').write(e.f[e.o(s):e.o(s) + z]); print(n, hex(s), z, e.f[e.o(s):e.o(s) + 16].hex())
