"""regtake.py name seconds fire(0/1) [threads main,server]: sampling with all registers -> logs/zm6/name.prr + name.prj; in the horde, always at the same place"""
import sys, os, re, json, time; sys.path.insert(0, '@BO3@/src'); A = sys.argv[1:]; sys.argv = ['x']
from remote import send; from ps3 import *
import proftake as PT, hold, give, crowd
name, sec, fire = A[0], float(A[1]), A[2] == '1'; want = (A[3] if len(A) > 3 else 'main,server').split(','); f = ftp()
P = [(n, b) for n, b in PT.known(f) if n in want]; assert P, 'keine Threads'; print([n for n, b in P])
g = give.load(f, 'minigun') if fire else 0; h = hold.cmd(f, 0x800) if fire else ''
send(f, crowd.prep(9) + ('scall %x; wait 900; %s' % (g, h) if fire else 'wait 100'), 40, 1, 9.5)
try:
    a = send(f, '%s; wait 400; mark prof; profr %d 700 ef0 0 f00 %s; mark ende' % (crowd.HOME, sec * 1000, ' '.join('%x' % b for n, b in P)), sec + 25, 1.5, sec + 1); print(a.strip()[-300:])
finally: print(send(f, hold.cmd(f, 0) + '; where', 15, 1.5).strip()[-120:])
m = re.search(r'mark prof n=(\d+) t=(\d+).*mark ende n=(\d+) t=(\d+)', a, re.S); n0, t0, n1, t1 = map(int, m.groups()); fm = (t1 - t0) / max(1, n1 - n0); f.quit(); time.sleep(2); f = ftp()
d = get(f, '/dev_hdd0/tmp/tee_dump.bin'); f.quit(); open(PT.D + name + '.prr', 'wb').write(d)
json.dump(dict(threads=[n for n, b in P], frame_ms=fm, words=58, build=os.environ.get('BUILD', '')), open(PT.D + name + '.rrj', 'w')); print('%d Byte, Bild %.2f ms = %.1f FPS' % (len(d), fm, 1000 / fm))
