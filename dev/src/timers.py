"""Takes the timing points of a measuring build out of the running game or puts them back: timers.py off|on [build] [patched elf]
Only the point that counts the pictures stays. The words are the original calls, the stubs stay in memory, so calls that are under way still return properly."""
import sys, struct, json; sys.path.insert(0, '@BO3@/src'); sys.stdout.reconfigure(encoding='utf8', errors='replace')
import ldfile; from ps3 import ftp
B = '@BO3@/build/'
def words(build='bo3zm12', base='patch/zm_all2.elf'):
    j = json.load(open(B + build + '.json')); f = open(B + build + '.elf', 'rb').read(); g = open(B + base, 'rb').read(); po = struct.unpack_from('>Q', f, struct.unpack_from('>Q', f, 32)[0] + 8)[0]
    u = lambda d, a: struct.unpack_from('>I', d, a - 0x10000 + po)[0]; t = j['sym']['table']; L = []; i_swap = u(f, j['sym']['cfg'] + 4 * 12)
    for i in range(j['sites']):
        s = u(f, t + 16 * i)
        if i == i_swap: keep = s; continue
        assert u(f, s) != u(g, s), hex(s); L.append((s, u(f, s), u(g, s)))
    return L, keep
if __name__ == '__main__':
    L, keep = words(*(sys.argv[2:4] if len(sys.argv) > 3 else [])); off = sys.argv[1] == 'off'; print(len(L), 'Messpunkte, bleibt: %x' % keep); f = ftp(); print(ldfile.load(f, [ldfile.words(s, o if off else n) for s, n, o in L])[-120:].strip()); f.quit()
