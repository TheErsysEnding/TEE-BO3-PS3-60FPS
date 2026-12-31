"""Writes the start script of my plugin (values the game reads only while it starts): startcfg.py "scene 800 720; mode 720"  |  startcfg.py off
Only in the XMB. scene W H: size of the 3D picture (original 960 720). mode 720|1080: buffer and output of the finished picture
(original at 1080p output: 1280x1080, at 720p output 1280x720)."""
import sys, struct; sys.path.insert(0, '@BO3@/src'); sys.stdout.reconfigure(encoding='utf8', errors='replace')
def lines(t):
    L = []
    for c in [x.split() for x in t.split(';') if x.strip()]:
        if c[0] == 'scene':
            w, h = int(c[1]), int(c[2]); assert 480 <= w <= 1280 and 480 <= h <= 1080 and w % 8 == 0 and h % 8 == 0, 'size'
            L += ['w32 e12f70 %08x' % (w << 16 | h), 'w32 e12f74 %08x' % (w << 16 | h)]
        elif c[0] == 'mode':                                  # first entry of the mode table becomes the 720p entry
            if c[1] == '720': L += ['w32 e0bc98 2', 'w32 e0bca0 050002d0', 'w32 e0bca4 050002d0']
        elif c[0] == 'raw': L.append(' '.join(c[1:]))
        else: raise SystemExit('unbekannt: ' + c[0])
    return L + ['r32 e0bc98 5', 'r32 e12f70 2']
if __name__ == '__main__':
    from ps3 import *
    if '(XMB)' not in state(): print('nicht im XMB, nichts gemacht'); sys.exit(1)
    t = '\n'.join([] if sys.argv[1] == 'off' else lines(sys.argv[1])) + '\nend\n'; f = ftp(); put(f, t.encode(), T + 'tee_auto_start.txt'); time.sleep(1)
    print('Startskript', 'gleich' if get(f, T + 'tee_auto_start.txt') == t.encode() else 'FEHLER', t.replace('\n', ' | ')); f.quit()
