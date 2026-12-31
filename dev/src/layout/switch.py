"""Files for switching the dense layout off and on in the running game (plugin command "words 0" / "words 1").
switch.py finished.elf map.json [upload]   -> build/words0.bin (off), words1.bin (on), words2.bin (hints in front of loads become nop), words3.bin (hints on)
Off: the old code gets its own first instructions back, then every entry of the copy jumps to the old place. On: the other way round. The order makes sure that never both places jump to each other."""
import sys, struct, json; sys.path.insert(0, '@BO3@/src'); sys.path.insert(0, '@BO3@/src/layout'); from seg import off, b as jump
B = '@BO3@/build/'
def pairs(f, J):
    w = lambda a: struct.unpack_from('>I', f, off(f, a))[0]; O = [(int(a, 16), int(x, 16), int(y, 16)) for a, (x, y) in J['old_changed'].items()]; D = [(int(a, 16), int(x, 16), int(y, 16)) for a, (x, y) in J['opd'].items()]
    s26 = lambda v: ((v & 0x3fffffc) ^ 0x2000000) - 0x2000000; E = sorted({a + s26(y): a for a, x, y in O}.items()); assert all(w(a) == y for a, x, y in O)      # two old places may share one place in the copy (a left out jump and its target): both mean the same
    O.sort()                                                           # by address: the plugin writes all words of a page at once
    S = sorted((int(a, 16), int(x, 16), int(y, 16)) for a, (x, y) in J.get('direct', {}).items()); assert all(w(a) == y for a, x, y in S)      # calls of old code straight into the copy (heat.straight): alone each way is right at any time
    return [(a, x) for a, x, y in O] + [(e, jump(e, a)) for e, a in E] + [(a, x) for a, x, y in S], [(e, w(e)) for e, a in E] + [(a, y) for a, x, y in O] + [(a, y) for a, x, y in S], D
if __name__ == '__main__':
    A = sys.argv; f = open(A[1], 'rb').read(); J = json.load(open(A[2])); P0, P1, D = pairs(f, J); I = [int(x, 16) for x in J['insert']]; W = lambda a: struct.unpack_from('>I', f, off(f, a))[0]; Q = [(0, P0), (1, P1)] + ([(2, [(a, 0x60000000) for a in I]), (3, [(a, W(a)) for a in I])] if I else [])
    for n, P in Q: open(B + 'words%d.bin' % n, 'wb').write(b''.join(struct.pack('>2I', *p) for p in P))
    print(len(P0), len(P1), 'Worte,', len(D), 'Funktionszeiger bleiben auf der Kopie,', len(I), 'Hinweise')
    if 'upload' in A:
        import io; from ps3 import *; x = ftp()
        for n, _ in Q: d = open(B + 'words%d.bin' % n, 'rb').read(); x.storbinary('STOR ' + T + 'tee_words%d.bin' % n, io.BytesIO(d)); assert x.size(T + 'tee_words%d.bin' % n) == len(d)
        x.quit(); print('auf der Konsole')
