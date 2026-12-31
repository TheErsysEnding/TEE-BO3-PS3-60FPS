"""hintload.py name [n0 n1]: puts the stubs of build/hs_<name>.json into the running game (nothing uses them yet) and uploads the switch files: "words n0" = without, "words n1" = with hints (default 0 1)"""
import sys, json, struct, io; sys.path.insert(0, '@BO3@/src'); A = sys.argv[1:]; sys.argv = ['x']
from ps3 import *; import ldfile
J = json.load(open('@BO3@/build/hs_%s.json' % A[0])); n0, n1 = (A[1:] + ['0', '1'])[:2] if len(A) > 2 else ('0', '1'); f = ftp(); at, code = int(J['stubs'][0], 16), bytes.fromhex(J['stubs'][1])
print(ldfile.load(f, [(at, code)]).strip()[-90:])
for n, P in ((n0, J['off']), (n1, J['on'])): d = b''.join(struct.pack('>2I', int(a, 16), int(w, 16)) for a, w in P); f.storbinary('STOR ' + T + 'tee_words%s.bin' % n, io.BytesIO(d)); assert f.size(T + 'tee_words%s.bin' % n) == len(d)
f.quit(); print('%s: %d Byte bei %x, %d Stellen, words %s = ohne, words %s = mit' % (A[0], len(code), at, len(J['on']), n0, n1))
