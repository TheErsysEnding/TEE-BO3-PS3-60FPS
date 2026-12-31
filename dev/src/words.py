"""Small code changes in the running match: words.py name on|off   (names below; every word is compared before)"""
import sys, struct; sys.path.insert(0, '@BO3@/src'); sys.stdout.reconfigure(encoding='utf8', errors='replace')
SETS = {'noaa': [(0x3d5c58, 0x418200b0, 0x48000150), (0x3d5e58, 0x8b440024, 0x8b5d07a1)]}     # last pass (edge smoothing) left out, the output reads the picture before it
if __name__ == '__main__':
    from ldfile import *; from ps3 import ftp; from rd import R
    S = SETS[sys.argv[1]]; exe = open('@BO3@/input/EBOOT.elf', 'rb').read(); assert all(struct.unpack_from('>I', exe, a - 0x10000)[0] == o for a, o, n in S); f = ftp(); now = {a: v[0] for a, v in R(f, [(a, 1) for a, *_ in S]).items()}
    assert all(now[a] in (o, n) for a, o, n in S), {hex(k): hex(v) for k, v in now.items()}; print(load(f, [words(a, n if sys.argv[2] == 'on' else o) for a, o, n in S])[-130:].strip()); f.quit()
