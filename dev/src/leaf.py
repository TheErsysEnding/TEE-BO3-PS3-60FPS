"""Quicker small functions in the running game: leaf.py light test|on|off|stat   (test = calculates both and compares)"""
import sys, re, struct, time; sys.path.insert(0, '@BO3@/src'); from abw import *; import ldfile, cload; P = '@BO3@/src/patch/'
AT, LTAB, LSTAT = 0xdca000, 0x2c98000, 0x2c98800; br = lambda a, t: 0x48000000 | (t - a) & 0x3fffffc
def rd(f, *A):
    a = send(f, '; '.join('r32 %x %d' % x for x in A), 20, 2); return [[int(x, 16) for x in m[1].split()] for m in re.finditer(r'^[0-9a-f]{8}: ([0-9a-f ]*)$', a, re.M)]
def light(f, c):
    if c in ('test', 'on'):
        ldfile.load(f, [ldfile.words(0x3d3414, bl(0x3d3414, 0x3d2c68))]); b, s = cload.build([P + 'light.S', P + 'light_k.S', P + 'light.c'], AT, ['LTAB=%#x' % LTAB, 'LSTAT=%#x' % LSTAT] + (['TEST'] if c == 'test' else []), 'light')
        ldfile.load(f, [(LTAB, bytes(16)), (LSTAT, bytes(128)), (AT, b)]); print(len(b), ldfile.load(f, [ldfile.words(0x3d3414, bl(0x3d3414, s['.light']))]).strip()[-60:]); return s['.light']
    if c == 'off': print(ldfile.load(f, [ldfile.words(0x3d3414, bl(0x3d3414, 0x3d2c68))]).strip()[-60:])
    if c == 'stat':
        w = rd(f, (LTAB, 4), (LSTAT, 19)); print('Tabelle fertig', w[0][0]); v = w[1]; print('Aufrufe %d  falsche Punkte %d  hoechste Abweichung %d  Koeffizienten falsch %d  schief %d  Lichtpunkte %s  Beispiel %s' % (v[0], v[2], v[3], v[4], v[5], v[6:15], ['%x' % x for x in v[15:19]]))
CAT, CST = 0xdcc000, 0x2c98900; B0, X0 = 0x38e00000, 0xf821ffc1
def cull(f, c, ahead=256):
    if c in ('test', 'on'):
        ldfile.load(f, [ldfile.words(0x985658, B0), ldfile.words(0x985580, X0)]); src = open(P + 'cull.S', encoding='utf8').read().replace('AHEAD', str(ahead)).replace(' .text\n', ' .text\n .globl _start\n_start: nop\n', 1); t = '@BO3@/build/leaf/cull.S'; open(t, 'w', newline='\n').write(src)
        b, s = cload.build([t] + (['@BO3@/build/leaf/cullorig.S', P + 'culltest.c'] if c == 'test' else []), CAT, ['WORK=%#x' % CST], 'cull'); e = [s['.t_ball'], s['.t_box']] if c == 'test' else [s['cull_ball'], s['cull_box']]
        ldfile.load(f, [(CST, bytes(64)), (CAT, b)])
        if c == 'test': print(send(f, 'scall %x 1234567 %x' % (s['.t_rnd'], 20000), 40, 3).strip()[-120:])
        print(len(b), ldfile.load(f, [ldfile.words(0x985658, br(0x985658, e[0])), ldfile.words(0x985580, br(0x985580, e[1]))]).strip()[-40:]); return e
    if c == 'off': print(ldfile.load(f, [ldfile.words(0x985658, B0), ldfile.words(0x985580, X0)]).strip()[-40:])
    if c == 'stat': print('Kugel/Kasten gerechnet %d %d, falsch %d %d, Beispiel %s, ausgedacht %d, falsch %d %d (ausserhalb %d)' % tuple(rd(f, (CST, 12))[0][:4] + [rd(f, (CST + 16, 4))[0]] + rd(f, (CST + 32, 4))[0]))
PAT, PST = 0xdce400, 0x2c98b00; C0, U0 = 0xf821ffc1, 0xf821fce1
def poly(f, c):
    old = [ldfile.words(0x3ebd38, C0), ldfile.words(0x3ebea8, U0)]
    if c in ('test', 'on'):
        ldfile.load(f, old); src = open(P + 'poly.S', encoding='utf8').read().replace(' .text\n', ' .text\n .globl _start\n_start: nop\n', 1)
        if c == 'test': src += ' .globl .n_cull\n.n_cull: b poly_cull\n .globl .n_cut\n.n_cut: b poly_cut\n'
        t = '@BO3@/build/leaf/poly.S'; open(t, 'w', newline='\n').write(src)
        b, s = cload.build([t] + (['@BO3@/build/leaf/polyorig.S', P + 'polytest.c'] if c == 'test' else []), PAT, ['WORK=%#x' % PST], 'poly'); e = [s['.t_cull'], s['.t_cut']] if c == 'test' else [s['poly_cull'], s['poly_cut']]
        assert PAT + len(b) <= 0xdcf000; ldfile.load(f, [(PST, bytes(256)), (PAT, b)]); print(len(b), ldfile.load(f, [ldfile.words(0x3ebd38, br(0x3ebd38, e[0])), ldfile.words(0x3ebea8, br(0x3ebea8, e[1]))]).strip()[-40:]); return e
    if c == 'off': print(ldfile.load(f, old).strip()[-40:])
    if c == 'stat':
        v = rd(f, (PST, 40))[0] + rd(f, (PST + 160, 20))[0]
        print('gerechnet %d %d, falsch %d %d, Beispiel %s\nEbenen %s\nEcken %s\nSchnitt mit Ecken %s\nErgebnis weg/ganz/geschnitten %s, nicht sichtbar %d' % (v[0], v[1], v[2], v[3], v[4:8], v[8:24], v[24:40], v[40:56], v[56:59], v[59]))
if __name__ == '__main__': f = ftp(); globals()[sys.argv[1]](f, sys.argv[2]); f.quit()
