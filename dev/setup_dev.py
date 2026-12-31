"""setup_dev.py <original program as ELF, or -> [NAME=value ...]     makes this folder usable on your PC. Run it once in a fresh copy.
1. Puts your own paths and addresses in place of the names @BO3@, @SDK@, @PS3_TEST@ ... (without values: this folder, C:/usr/local, C:/RPCS3).
   Example: python setup_dev.py zm_all10.elf PS3_TEST=<address of the test console>
2. Lists of changed words need the old words of the game to check that they are applied to the right program. Longer pieces are not in this repo ("original");
   they are filled in from your own program. It has to be version 19 (build/patch/zm_all10.elf). With - instead of a file this step is left out."""
import os, sys, re, json
H = os.path.dirname(os.path.abspath(__file__)); A = sys.argv[1:]
if not A: sys.exit(__doc__)
V = dict(BO3=H.replace(os.sep, '/'), SDK='C:/usr/local', RPCS3='C:/RPCS3', HOME=os.path.expanduser('~').replace(os.sep, '/')); V.update(x.split('=', 1) for x in A[1:])
R = {}
for n in ('BO3', 'SDK', 'RPCS3'):
    v = V[n]; d, r = v[0], v[2:]; R['@%s@' % n] = v; R['@%s_WSL@' % n] = '/mnt/' + d.lower() + r; R['@%s_SH@' % n] = '/' + d.lower() + r; R['@%s_B@' % n] = v.replace('/', '\\'); R['@%s_BB@' % n] = v.replace('/', '\\\\')
for n in V: R.setdefault('@%s@' % n, V[n])
E = None
if A[0] != '-': sys.path.insert(0, H + '/src'); from elfppc import Elf; E = Elf(A[0])
def fill(x):
    n = 0
    if isinstance(x, dict): return sum(fill(v) for v in x.values())
    if not isinstance(x, list): return 0
    if len(x) > 1 and x[1] == 'original' and isinstance(x[0], str): x[1] = '%08x' % E.u(int(x[0], 16)); return 1
    return sum(fill(v) for v in x)
f = w = 0
for d, ds, fs in os.walk(H):
    for g in fs:
        p = os.path.join(d, g)
        if g == 'setup_dev.py' or not g.endswith(('.py', '.S', '.c', '.h', '.sh', '.md', '.json', '.ps1', '.ld', '.cs', '.txt', '.log')): continue
        t = o = open(p, encoding='utf8', newline='').read()
        if '@' in t: t = re.sub(r'@[A-Z0-9_]+@', lambda m: R.get(m[0], m[0]), t)
        if E and g.endswith('.json') and '"original"' in t: J = json.loads(t); w += fill(J); t = json.dumps(J, indent=1) + '\n'
        if t != o: open(p, 'w', encoding='utf8', newline='').write(t); f += 1
print(f, 'files changed,', w, 'words filled in')
