"""Clean picture: the drawing thread stands still while the picture on the screen is copied.  still.py name [yaw ...]   -> logs/shots/name_yaw.png (1280x720)"""
import sys, time, struct, re; sys.path.insert(0, '@BO3@/src'); sys.stdout.reconfigure(encoding='utf8', errors='replace', line_buffering=True)
from ps3 import *; from remote import send; import numpy as np; from PIL import Image
S = '@BO3@/logs/shots/'; T = '/dev_hdd0/tmp/'
def buffers(f):
    B = {}
    for i in range(6):
        for m in re.finditer(r'shot buffer (\d) offset ([0-9a-f]+) pitch (\d+) size (\d+)x(\d+)', send(f, 'shot; wait 33; shot; wait 50; shot', 20, 1.5)): B[int(m[1])] = (int(m[2], 16), int(m[3]), int(m[4]), int(m[5]))
        if len(B) >= 2: break
    return B
def still(f, name, B, pre=''):
    L = sorted(set(B.values())); a = send(f, pre + 'snap ' + ' '.join('%x %x' % (0xc0000000 + o, p * h) for o, p, w, h in L), 70, 1.5); assert 'snap ok' in a, a
    d = get(f, T + 'tee_dump.bin'); i = 64; out = []
    for o, p, w, h in L:
        ad, n = struct.unpack('>II', d[i:i + 8]); assert ad == 0xc0000000 + o and n == p * h, (hex(ad), n); b = np.frombuffer(d[i + 8:i + 8 + n], np.uint8).reshape(h, p, 1)[:, :w * 4].reshape(h, w, 4)[:, :, 1:4]; i += 8 + n
        im = Image.fromarray(b).resize((1280, 720), Image.LANCZOS); q = S + '%s_%x.png' % (name, o); im.save(q); out.append(q)
    return out
if __name__ == '__main__':
    f = ftp(); B = {0: (0x23b0000, 5120, 1280, 1080), 1: (0x2900000, 5120, 1280, 1080)}      # both display buffers at 1080p output (buffers(f) looks them up, slow)
    send(f, 'gpu 1; wait 200', 20, 1)
    for yaw in (sys.argv[2:] or ['']): print(still(f, sys.argv[1] + ('_' + yaw if yaw else ''), B, 'tp 857 -5331 128 0 %s; wait 800; ' % yaw if yaw else ''))
    f.quit()
