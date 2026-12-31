"""Sends a script to the remote control plugin and waits for the answer: remote.py "line; line; ..." [seconds] [shotname]"""
import sys, time; sys.path.insert(0, '@BO3@/src'); sys.stdout.reconfigure(encoding='utf8', errors='replace')
from ps3 import *
def send(f, text, secs=40, step=3, first=0):       # webMAN is fragile: ask rarely; first = expected duration, no question before
    old = get(f, T + 'tee_auto_ok.txt'); time.sleep(1); body = '\n'.join(x.strip() for x in text.replace(';', '\n').split('\n') if x.strip()) + '\nend\n'
    time.sleep(.5); put(f, body.encode(), T + 'tee_auto.txt'); end = time.time() + secs + first; time.sleep(first)
    while time.time() < end:
        time.sleep(step); a = get(f, T + 'tee_auto_ok.txt')
        if a and a != old and b'done ' in a: return a.decode('latin1')
    return 'KEINE ANTWORT ' + (a or b'').decode('latin1')[-200:]
def picture(f, name):
    import numpy as np; from PIL import Image
    d = get(f, T + 'tee_shot.raw'); n = 640 * 360 * 4
    if not d or len(d) < n: return 'Bild unvollstaendig %d' % len(d or b'')
    a = np.frombuffer(d[:n], np.uint8).reshape(360, 640, 4)[:, :, 1:4]; p = '@BO3@/logs/shots/%s.png' % name; Image.fromarray(a).save(p); return p
if __name__ == '__main__':
    import os; os.makedirs('@BO3@/logs/shots', exist_ok=True); f = ftp()
    print(send(f, sys.argv[1], float(sys.argv[2]) if len(sys.argv) > 2 else 40))
    if len(sys.argv) > 3: time.sleep(3); print(picture(f, sys.argv[3]))
    f.quit()
