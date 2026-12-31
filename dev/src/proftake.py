"""Takes a sampling profile of the running game: proftake.py name [ms] [us]   -> logs/zm6/name.prf + name.prj (threads, duration of a picture)
Finds the threads itself: a test thread with known register values gives the process pointer, all threads with it are listed, known ones are picked by priority and stack."""
import sys, re, json, time, os; sys.path.insert(0, '@BO3@/src'); sys.stdout.reconfigure(encoding='utf8', errors='replace', line_buffering=True)
from remote import send; from ps3 import *
D = '@BO3@/logs/zm6/'
def threads(f):
    a = send(f, 'kvic; kscan 5445453141424301', 40, 3); L = re.search(r'\n([0-9a-f ]+)\nhits (\d+) t=', a)[1].split(); pr = None
    for x in L[::-1]:
        b = int(x, 16) - 0x78; w = re.search(r'%08x: (.*)' % (b - 0x58), send(f, 'kpk %x b' % (b - 0x58), 20, 1.5))[1].split()
        if w[8].startswith('8000') and w[6].startswith('00000000d0') and w[7] == '0000000000004000': pr = w[8]; break
    a = send(f, 'kthr ' + pr, 40, 3); T = [(int(m[1], 16), int(m[2], 16) - 768, int(m[3], 16), int(m[4], 16), int(m[5], 16), int(m[6], 16)) for m in re.finditer(r'^([0-9a-f]{8}) nr ([0-9a-f]+) kst ([0-9a-f]+) fn ([0-9a-f]+) st ([0-9a-f]+) ([0-9a-f]+)', a, re.M)]
    return pr, T
def pick(T):
    """main, server, drawing, job helper, async worker, sound"""
    g = lambda **k: [t for t in T if all(dict(prio=t[1], fn=t[3], size=t[5])[n] == v for n, v in k.items())]
    P = [('main', g(prio=1009, size=0x50000)), ('server', g(prio=1010, size=0x60000)), ('draw', g(prio=1002, size=0x30000)), ('helper', g(prio=1012, fn=0x18c68)), ('async', g(prio=1015, fn=0x18c68)), ('sound', g(prio=900, size=0x18000))]
    return [(n, t[0][0]) for n, t in P if t], [n for n, t in P if len(t) != 1]
KF = '@BO3@/build/threads.json'
def known(f):
    """the threads of THIS start of the game. Their places in the kernel are only valid until the game ends: on 2026-12-30 the sampler ran with
    the places of an earlier start and the console froze. So the start time (clock minus running time of the plugin) belongs to the saved list."""
    a = send(f, 'where', 15, 1); start = time.time() - int(re.findall(r'done \d+ t=(\d+)ms', a)[-1]) / 1000
    try: J = json.load(open(KF)); ok = abs(J['start'] - start) < 15 and J['p']
    except Exception: ok = None
    if ok: return J['p']
    for i in range(4):                                                    # now and then the search finds nothing at the first try
        pr, T = threads(f); P, bad = pick(T); print('Threads neu gesucht, nicht eindeutig:', bad)
        if [n for n, b in P][:3] == ['main', 'server', 'draw']: break
        time.sleep(4)
    if [n for n, b in P][:3] != ['main', 'server', 'draw']: sys.exit('Threads nicht gefunden')
    json.dump(dict(start=start, p=P), open(KF, 'w')); return P
if __name__ == '__main__':
    name = sys.argv[1]; ms = int(sys.argv[2]) if len(sys.argv) > 2 else 30000; us = int(sys.argv[3]) if len(sys.argv) > 3 else 1500; f = ftp()
    pr, T = threads(f); P, bad = pick(T); print('Prozess', pr, len(T), 'Threads', P, 'nicht eindeutig:', bad)
    # the console's file server drops a connection that is silent for long: open a new one after the measurement
    body = 'mark prof; prof %d %d ef0 0 f00 %s; mark ende' % (ms, us, ' '.join('%x' % b for n, b in P)); time.sleep(1); put(f, (body.replace('; ', '\n') + '\nend\n').encode(), '/dev_hdd0/tmp/tee_auto.txt'); f.quit(); time.sleep(ms / 1000 + 6); f = ftp()
    a = ''
    for i in range(12):
        a = (get(f, '/dev_hdd0/tmp/tee_auto_ok.txt') or b'').decode('latin1')
        if 'mark ende' in a and 'done ' in a: break
        time.sleep(3)
    print(a.strip())
    m = re.search(r'mark prof n=(\d+) t=(\d+).*mark ende n=(\d+) t=(\d+)', a, re.S); n0, t0, n1, t1 = map(int, m.groups()); fm = (t1 - t0) / max(1, n1 - n0); time.sleep(1)
    d = get(f, '/dev_hdd0/tmp/tee_dump.bin'); f.quit(); open(D + name + '.prf', 'wb').write(d)
    json.dump(dict(threads=[n for n, b in P], frame_ms=fm, words=26, build=os.environ.get('BUILD', 'bo3zm12')), open(D + name + '.prj', 'w')); print('%d Byte, Bild %.2f ms = %.1f FPS' % (len(d), fm, 1000 / fm))
