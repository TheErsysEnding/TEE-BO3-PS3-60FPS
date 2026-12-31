"""New limits of the block-wise depth rejection and figures before walls, in the running match: zcset.py on|off|limits"""
import sys; sys.path.insert(0, '@BO3@/src'); sys.stdout.reconfigure(encoding='utf8', errors='replace')
from order import SWAP; import ldfile; from ps3 import ftp
LIM = [(0x3c81f4, 0x6084ffff, 0x60840020), (0x3c81f8, 0x60a5ffff, 0x60a50100)]
def put(f, o, l): return ldfile.load(f, [ldfile.words(a, new if o else old) for a, old, new in SWAP] + [ldfile.words(a, new if l else old) for a, old, new in LIM])
if __name__ == '__main__':
    m = sys.argv[1]; f = ftp(); print(put(f, m == 'on', m != 'off')[-110:].strip()); f.quit()
