"""Read words from the running game: rd.py "addr n; addr n" [times] (one connection); use as module: R(f, [(addr, n), ...]) -> {addr: [words]}"""
import sys, re; sys.path.insert(0, '@BO3@/src')
from remote import send
from ps3 import ftp
def R(f, L, secs=20):
    a = send(f, '\n'.join('r32 %x %x' % t for t in L), secs, 1.5); return {int(m.group(1), 16): [int(x, 16) for x in m.group(2).split()] for m in re.finditer(r'^([0-9a-f]{8}):((?: [0-9a-f]{8})+)', a, re.M)}
if __name__ == '__main__':
    f = ftp(); L = [(int(t.split()[0], 16), int(t.split()[1]) if len(t.split()) > 1 else 1) for t in sys.argv[1].split(';')]
    for i in range(int(sys.argv[2]) if len(sys.argv) > 2 else 1): print({'%x' % k: ['%x' % x for x in v] for k, v in R(f, L).items()})
    f.quit()
