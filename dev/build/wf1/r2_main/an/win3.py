"""window again: steps of the scene and the physics behind the waits, with own code cut at its symbols; targets = functions that WRITE trees (list from their code), objects, handles, bits, the weapon object, the time step"""
import sys; sys.path.insert(0, '@BO3@/build/wf1/r2_main/an'); from cg import *
import struct
# own code: cut at the symbols of the finished program, so that a stub that jumps back into a function is not mixed up with its neighbours
from elfppc import Elf
own = sorted({a for a, nm in getattr(C.E, 'syms', {}).items()} if hasattr(C.E, 'syms') and isinstance(C.E.syms, dict) else [])
print('own symbols', len(own))
X = users(0x27b38c0, 0x27b3a00); D1 = users(0x22ce000, 0x22ce200); D2 = users(0x231e800, 0x231e900); F = users(0xf36780, 0xf36880); WP = users(0xf244c8, 0xf244cc)
print('calls inside 16b608:', ' '.join('%x>%x' % (a, t) for a, t in SITES[0x16b608]))
print('16b608 ends', '%x' % fend(0x16b608)); print('who calls 154ee0:', ' '.join('%x' % f for f in G if 0x154ee0 in G[f])); print('f244c8 w:', ' '.join('%x' % f for f, L in WP.items() if any(36 <= o <= 39 or 44 <= o <= 45 for a, v, o in L)))
for f, L in sorted(F.items()): print('%x' % f, ' '.join('%x:%x%s' % (a, v, 'w' if 36 <= o <= 39 or 44 <= o <= 45 else 'r' if o >= 32 else 'a') for a, v, o in L[:6]))
