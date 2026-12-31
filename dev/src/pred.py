"""Shorter player prediction in the running game: pred.py load|test|unload|on|off|stat|log   (test = only compares, the game calculates the whole way)"""
import sys, os, re, struct; sys.path.insert(0, '@BO3@/src'); from abw import *; import ldfile, cload
AT, WORK = ldfile.CODE['pred'][0], ldfile.AREA['pred'][0]; P = '@BO3@/src/patch/'; CALL, COPY = 0x119334, 0x118e54; BASE = 32 + 11904 + 16 * 368; SIZE = BASE + 64 + 8 + 768 + 4 + 1600
def code(test=False, c=P + 'pred.c'): return cload.build([P + 'pred.S', c], AT, ['WORK=%#x' % WORK] + (['TEST'] if test else []))
def install(f, test=False, c=P + 'pred.c'):
    assert not test or re.search('16e030: 482aa', send(f, 'r32 16e030 1', 10, 1)), 'the picture recorder is active, its place is needed'
    remove(f, True); b, s = code(test, c); assert len(b) <= ldfile.CODE['pred'][1] and BASE <= ldfile.AREA['pred'][1]; print(len(b), 'Byte Code', 'Pruefung' if test else 'scharf')
    ldfile.load(f, [(WORK, bytes(32))] + ([(WORK + BASE, bytes(64 + 8 + 768 + 4 + 1600))] if test else []) + [(AT, b)]); print(ldfile.load(f, [ldfile.words(CALL, bl(CALL, s['h_pmove'])), ldfile.words(COPY, bl(COPY, s['h_snap']))]).strip()[-80:])
def remove(f, quiet=False): r = ldfile.load(f, [ldfile.words(CALL, bl(CALL, 0x73cdb8)), ldfile.words(COPY, 0x386002e8)]).strip()[-80:]; quiet or print(r)
def clear(f): ldfile.load(f, [(WORK, struct.pack('>2I', 0, 0)), (WORK + BASE, bytes(64 + 8 + 768 + 4 + 1600))])
def rd(f, *A):
    a = send(f, '; '.join('r32 %x %d' % x for x in A), 20, 2); return [[int(x, 16) for x in m[1].split()] for m in re.finditer(r'^[0-9a-f]{8}: (.*)$', a, re.M)]
def stat(f, test=True):
    L = rd(f, (WORK, 8), *([(WORK + BASE, 16), (WORK + BASE + 72, 64), (WORK + BASE + 72 + 256, 64), (WORK + BASE + 72 + 512, 64)] if test else [])); w = L[0]
    print('aus %d gueltig %d  behalten %d  ganz gerechnet %d  zu viele %d' % (w[0], w[1], w[5], w[6], w[7]))
    if not test: return w
    n = ['Staende', 'gleich', 'Konflikt', 'Zeit fehlt', 'Bewegtes', 'Probe gut', 'Probe falsch', 'zu viele', 'hoechstens Woerter', 'Summe Woerter', 'Bewegungen', 'verpasst', 'Ortsfehler neu', 'Ortsfehler alt', 'groesster', 'stehend']; print('  '.join('%s %d' % (k, v) for k, v in zip(n, L[1])))
    for t, l in zip(('Konflikt in', 'Probe falsch in', 'uebernommen'), L[2:]): print('  %-16s %s' % (t, ' '.join('%d:%d' % (4 * l[i], l[i + 1]) for i in range(0, 64, 2) if l[i + 1])))
def log(f, most=12):
    w = rd(f, (WORK + BASE + 72 + 768, 401))[0]; fl = lambda x: struct.unpack('>f', struct.pack('>I', x))[0]; G = {}
    for i in range(80):
        k, s, u, c, t = w[1 + 5 * i:6 + 5 * i]
        if t: G.setdefault(k, []).append((s, u, c, t))
    show = lambda x: '%.5g' % fl(x) if 1e-6 < abs(fl(x)) < 1e7 else '%x' % x
    for k, v in sorted(G.items(), key=lambda x: -len(x[1]))[:most]: print('  %s %5d %2d mal: ' % ('Konflikt' if k >> 31 else 'Probe', k & 0xffff, len(v)) + ' | '.join(('Server %s vorher %s jetzt %s' if k >> 31 else 'richtig %s meins %s (%s)') % tuple(map(show, x[:3])) for x in v[-3:]))
if __name__ == '__main__':
    f = ftp(); c = sys.argv[1]
    if c in ('load', 'test'): install(f, c == 'test')
    elif c == 'unload': remove(f)
    elif c == 'back':                                                        # the version which is built into the program
        E = open('@BO3@/build/patch/zm_all9.elf', 'rb').read(0xe00000); print(ldfile.load(f, [ldfile.words(a, struct.unpack_from('>I', E, a - 0x10000)[0]) for a in (CALL, COPY)]).strip()[-60:])
    elif c in ('on', 'off'): print(send(f, 'w32 %x %d' % (WORK, c == 'off'), 20, 2).strip()[-60:])
    elif c == 'log': log(f)
    else: stat(f, len(sys.argv) < 3)
    f.quit()
