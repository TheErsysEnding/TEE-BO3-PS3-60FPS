"""frameget.py name: only fetches the picture memory that framedump.py's command has written on the console (when its answer came too late) and ends the pause menu"""
import sys, os, time; sys.path.insert(0, '@BO3@/src'); A = sys.argv[1:]; sys.argv = ['x']; sys.stdout.reconfigure(encoding='utf8', errors='replace', line_buffering=True)
from remote import send; from ps3 import *; import http.client
name = A[0]; D = '@BO3@/logs/snap/%s/' % name; os.makedirs(D, exist_ok=True); f = ftp(); t = time.time()
a = b''
for i in range(60):
    a = get(f, T + 'tee_auto_ok.txt') or b''
    if b'done ' in a and (b'snap ok' in a or b'gpu off' in a): break
    time.sleep(8)
print(a.decode('latin1')[-300:]); assert b'done ' in a and (b'snap ok' in a or b'gpu off' in a); paused = b'gpu off' not in a; f.quit(); pause(3)
c = http.client.HTTPConnection(IP, 80, timeout=60); c.request('GET', T + 'tee_dump.bin'); r = c.getresponse(); want = int(r.getheader('Content-Length') or 0); n = 0
with open(D + 'frame.cmd', 'wb') as o:
    while n < want:
        b = r.read(min(1 << 20, want - n))
        if not b: break
        o.write(b); n += len(b)
c.close(); print(n, 'Byte, angekuendigt', want, 'soll', 64 + 16 + 0x9300000 + 0xf900000, '%.0f s' % (time.time() - t)); 
if paused: f = ftp(); print(send(f, 'gpu 0; pad 150 0008; wait 500; where', 15, 1.5).strip()[-160:]); f.quit()
sys.exit(n != want or n < 0x18c00000)
