"""Ends with 3 when a match is running on the console (level time not 0), so that a run never quits somebody's game. Reads only."""
import sys; sys.path.insert(0,'@BO3@/src'); sys.argv=['x']
from ps3 import *; import playtest
if '(XMB)' in state(): print('im XMB'); sys.exit(0)
r=playtest.look(1); print('Partie laeuft, nichts gemacht' if r and r[0][1] else 'keine Partie'); sys.exit(3 if r and r[0][1] else 0)
