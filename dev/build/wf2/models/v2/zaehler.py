"""zaehler.py [switch] [smallest draw]: runs ON THE CONSOLE (leading session only). Needs the live part (partlive.py part/live/part.json or part/live2/part.json upload, words 1); with live2 the switch 1d is everything.
Switches the counters on for about one second (switch value + 2, default f = everything), reads them twice and prints the numbers per picture; at the end the switch stands at the value without counters."""
import sys, re; sys.path.insert(0, '@BO3@/src'); A = sys.argv[1:]; sys.argv = ['x']; sys.stdout.reconfigure(encoding='utf8', errors='replace')
from remote import send; from ps3 import ftp
AT, CNT = 0xd98004, 0x2c9e600; sw = (int(A[0], 16) if A else 13) | 2; mn = int(A[1], 16) if len(A) > 1 else 3; lists = (2 if sw & 1 else 0) + (2 if sw & 4 else 0) + (2 if sw & 8 else 0) + (1 if sw & 0x10 else 0) + (1 if sw & 0x20 else 0); f = ftp()
try: a = send(f, 'code %x %x %x; wait 600; r32 %x 10; wait 1000; r32 %x 10; code %x %x' % (AT, sw, mn, CNT, CNT, AT, sw & ~2), 15, 1.5, 5)
finally: f.quit()
R = [[int(x, 16) for x in m.split()] for m in re.findall(r'%08x:((?: [0-9a-f]{8}){16})' % CNT, a)]
if len(R) != 2: print(a); sys.exit('counters not found')
D = [(y - x) & 0xffffffff for x, y in zip(*R)]; n = D[13] / max(lists, 1); print('pictures in between: %.1f (lists begun: %d)' % (n, D[13]))
for i, t in enumerate(('draws seen', 'draws taken', 'triangles in', 'triangles left', 'draws unchanged', 'draws empty', 'corners loaded', 'wide pieces', 'triangles kept because their corners lie too far apart', 'command memory refused (must be 0)')): print('%10.1f  %s' % (D[i] / max(n, 1e-9), t))
print('%10.3f  ms of SPE time in the filter (all lists together, transfers included)' % (D[14] / max(n, 1e-9) / 79800)); print('%10.1f  calls' % (D[15] / max(n, 1e-9)))
