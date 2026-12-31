"""Samples of the graphics chip's read position: rsxs.py take name [n] [us] ["commands before; ..."] | rsxs.py show name [step] (step: list the longest places in it)
Per drawing step: ms per picture the chip's front end spends there, and how much of it is waiting for commands of the SPEs (jump to itself) or for the main processor"""
import sys, json, struct, time, collections; sys.path.insert(0, '@BO3@/src'); sys.stdout.reconfigure(encoding='utf8', errors='replace')
L = '@BO3@/logs/zm6/'; NAMES = [n for a, n in json.load(open('@BO3@/src/bo3zm107g.json'))['gpu']]
def take(name, n=5000, us=40, pre=''):
    from remote import send; from ps3 import ftp, get, T
    f = ftp(); print(send(f, (pre + '; ' if pre else '') + 'rsx %d %d' % (n, us), 40).strip()); time.sleep(1); d = get(f, T + 'tee_dump.bin'); f.quit(); open(L + name + '.rsx', 'wb').write(d); print(len(d), 'Byte')
def load(name):
    d = open(L + name + '.rsx', 'rb').read(); S = [struct.unpack_from('>4I', d, i) for i in range(0, len(d) // 16 * 16, 16)]
    return [(t / 79.8e3, g, w, l >> 24, l & 0xffffff) for t, g, w, l in S if t]
def kind(g, w, p):
    if (g & 0xffffff) == p: return 'leer'                                   # everything handed over is read
    if w >> 29 == 1 and (w & 0x1ffffffc) == g: return 'SPE'                 # jump to itself: commands not there yet
    if w & 0xffff in (0x68, 0x1d6c, 0x1d70, 0x64): return 'Semaphor'
    return 'arbeitet'
def show(name, step=None):
    S = load(name); n = 0; K = collections.defaultdict(lambda: collections.Counter()); last = 0; pic = 0; A = collections.Counter(); W = {}
    for a, b in zip(S, S[1:]):
        dt = b[0] - a[0]; k = kind(a[1], a[2], a[4]); K[a[3]][k] += dt
        if a[3] == 2 and last != 2: pic += 1                                # label 2 = end of step 0, the last mark of a picture
        last = a[3]
        if step is not None and a[3] - 1 >> 1 == step and a[3]: A[a[1]] += dt; W[a[1]] = (a[2], k)
    T = S[-1][0] - S[0][0]; print('%s: %d Proben, %.1f ms, alle %.0f us, Bilder etwa %d' % (name, len(S), T, 1000 * T / len(S), pic)); pic = max(pic, 1)
    print('%-32s %8s %8s %8s %8s %8s   (ms pro Bild)' % ('nach Marke', 'gesamt', 'arbeitet', 'SPE', 'Semaphor', 'leer')); G = collections.Counter()
    for k in sorted(K):
        c = K[k]; nm = 'keine' if not k else ('Anfang ' if (k - 1) % 2 == 0 else 'Ende   ') + NAMES[k - 1 >> 1] if k - 1 >> 1 < len(NAMES) else str(k)
        for x in c: G[x] += c[x]
        if sum(c.values()) / pic > .02: print('%-32s %8.2f %8.2f %8.2f %8.2f %8.2f' % (nm, sum(c.values()) / pic, c['arbeitet'] / pic, c['SPE'] / pic, c['Semaphor'] / pic, c['leer'] / pic))
    print('%-32s %8.2f %8.2f %8.2f %8.2f %8.2f' % ('alles', sum(G.values()) / pic, G['arbeitet'] / pic, G['SPE'] / pic, G['Semaphor'] / pic, G['leer'] / pic))
    for g, t in A.most_common(25): print('  %8x %6.2f ms  %08x %s' % (g, t / pic, W[g][0], W[g][1]))
if __name__ == '__main__':
    a = sys.argv
    if a[1] == 'take': take(a[2], int(a[3]) if len(a) > 3 else 5000, int(a[4]) if len(a) > 4 else 40, a[5] if len(a) > 5 else ''); show(a[2])
    else: show(a[2], int(a[3]) if len(a) > 3 else None)
