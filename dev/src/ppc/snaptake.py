"""snaptake.py name [fire]   (fire: in the middle of constant fire of the Death Machine into the fixed crowd)   snapshot of the whole memory of the running game (plugin command "snapall": the drawing thread is stopped after a picture, main and server thread run out of work and wait)
-> logs/snap/name/mem.bin + snap.json (regions: address, length, file, offset; registers are not contained).  About 200 MB, contains game data: never pass it on, never into the repo"""
import sys, os, json, struct, time, re; sys.path.insert(0, '@BO3@/src'); name = sys.argv[1]; FIRE = sys.argv[2:] == ['fire']; sys.argv = ['x']
from remote import send; from ps3 import *
D = '@BO3@/logs/snap/%s/' % name; os.makedirs(D, exist_ok=True); f = ftp(); t = time.time()
if FIRE:
    import hold, give, crowd; g = give.load(f, 'minigun'); pre, post = crowd.prep(9) + 'scall %x; wait 900; %s; %s; wait 2500; ' % (g, crowd.HOME, hold.cmd(f, 0x800)), hold.cmd(f, 0) + '; '
else: pre = post = ''
a = send(f, pre + 'maps; snapall; ' + post + 'where', 170, 3, 40 if FIRE else 25); print(a.strip()[-900:]); assert 'snap ok' in a; f.quit(); time.sleep(3); f = ftp(); n = f.size('/dev_hdd0/tmp/tee_dump.bin'); print('%d MB, %.0f s' % (n >> 20, time.time() - t)); t = time.time()
with open(D + 'mem.bin', 'wb') as g: f.retrbinary('RETR /dev_hdd0/tmp/tee_dump.bin', g.write, 1 << 18)
print('geholt in %.0f s' % (time.time() - t)); assert os.path.getsize(D + 'mem.bin') == n
f.delete('/dev_hdd0/tmp/tee_dump.bin'); f.quit()                      # my own file, large
R = []; o = 64
with open(D + 'mem.bin', 'rb') as g:
    while o < n: g.seek(o); a, k = struct.unpack('>2I', g.read(8)); R.append(['%x' % a, k, 'mem.bin', o + 8]); o += 8 + k
assert o == n; json.dump(dict(regions=R, regs={}, build=os.environ.get('BUILD', '')), open(D + 'snap.json', 'w', newline='\n')); print(len(R), 'Bereiche', sum(r[1] for r in R) >> 20, 'MB')
