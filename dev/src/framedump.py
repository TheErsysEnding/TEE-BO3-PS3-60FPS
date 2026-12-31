"""framedump.py name [scene] [fire]: everything the graphics chip needs for one picture: the whole memory it can reach (30000000 + 9f 00000, chip memory c0000000 + f9 00000) while the game stands in the pause menu.
Result logs/snap/<name>/frame.cmd (same form as the recordings of cmdscan.py: header 64 bytes, then address, length, data) + shot.png. Game data, stays on this PC."""
import sys, os, time; sys.path.insert(0, '@BO3@/src'); A = sys.argv[1:]; FIRE = 'fire' in A; A = [x for x in A if x != 'fire']; sys.argv = ['x']; sys.stdout.reconfigure(encoding='utf8', errors='replace', line_buffering=True)
from remote import send, picture; from ps3 import *; import crowd, http.client
SC = [(857, -5331, 0), (857, -5331, 90), (1400, -5335, 180), (857, -5331, 180)]; name = A[0]; x, y, yaw = SC[int(A[1]) if len(A) > 1 else 0]; D = '@BO3@/logs/snap/%s/' % name; os.makedirs(D, exist_ok=True); f = ftp(); t = time.time()
try:
    if FIRE:  # as in pausab.py fire: Death Machine into the horde, pause menu while the button is still held
        import give, hold; g = give.load(f, 'minigun')
        send(f, 'w32 %x 1f4; tp %d %d 128 0 %d; wait 9000; scall %x; wait 900; tp %d %d 128 0 %d; %s; wait 1500; pad 150 0008; wait 1500; %s' % (crowd.total(), x, y, yaw, g, x, y, yaw, hold.cmd(f, 0x800), hold.cmd(f, 0)), 40, 1.5, 14)
        print(send(f, 'gpu 1; wait 600; shot; where', 20, 1.5).strip()[-200:])
    else: print(send(f, 'w32 %x 1f4; tp %d %d 128 0 %d; wait 4000; tp %d %d 128 0 %d; wait 300; pad 150 0008; wait 1500; gpu 1; wait 600; shot; where' % (crowd.total(), x, y, yaw, x, y, yaw), 40, 1.5, 7).strip()[-200:])
    p = picture(f, 'frame_' + name); print(p)
    a = send(f, 'snap 30000000 9f00000 c0000000 f900000', 900, 8, 45); print(a.strip()[-120:], '%.0f s' % (time.time() - t)); assert 'snap ok' in a
    f.quit(); pause(3); c = http.client.HTTPConnection(IP, 80, timeout=60); c.request('GET', T + 'tee_dump.bin'); r = c.getresponse(); want = int(r.getheader('Content-Length') or 0); n = 0        # big files only over HTTP, see ps3.get
    with open(D + 'frame.cmd', 'wb') as o:
        while n < want:
            b = r.read(min(1 << 20, want - n))
            if not b: break
            o.write(b); n += len(b)
    c.close(); again(f); print(n, 'Byte, angekuendigt', want, 'soll', 64 + 16 + 0x9f00000 + 0xf900000, '%.0f s' % (time.time() - t)); import shutil; shutil.copy(p, D + 'shot.png')
finally: print(send(f, 'gpu 0; pad 150 0008; wait 500; where', 15, 1.5).strip()[-160:]); f.quit()
