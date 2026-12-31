"""two versions of our own part in one session: version A in place, version B (other programs, other places of the numbers) loaded over it with cleared work memory, both ways; then the author's stub and ours one after the other"""
import sys, struct, json, os, subprocess, shutil; sys.argv = ['x']; D0 = '@BO3@/build/wf2/attack_post/'; sys.path[:0] = [D0]
import t_fix as F, mkpart, chk, pbsets
from fx import asm, text
V = D0 + 'ver/'; os.makedirs(V, exist_ok=True)
def make(name, forms, regs):
    sv = mkpart.build(forms, None, out=V + name + '.S', R=regs); J = {'at': 'd3b200', 'work': '2c9b800', 'parts': {name: {'files': ['build/wf2/attack_post/ver/%s.S' % name], 'defs': {'FIXW': 'work+0', 'TEST': 1}, 'zero': sv, 'places': mkpart.FIXPL}}, 'variants': {'0': [], '1': [name]}}
    open(V + name + '.json', 'w', newline='\n').write(json.dumps(J)); r = subprocess.run([sys.executable, '@BO3@/src/partlive.py', V + name + '.json'], capture_output=True, text=True, env={**os.environ, 'BUILD': 'bo3zm19s', 'PYTHONIOENCODING': 'utf8'}); assert r.returncode == 0, r.stderr[-800:]
    return open(V + name + '.bin', 'rb').read(), F.symbols(V + name + '.elf'), {k: bytes(v) for k, v in forms.items()}
new = chk.frompart(D0 + 'fixp.S'); old = dict(fz=asm([v for k, v in pbsets.FZT.items() if k.startswith('fz3')][0]), cc=asm(pbsets.CCT['cc1 vectors']), cn=new['cn'], fx=asm(pbsets.notxl(pbsets.FXB)))
A = make('va', new, {'fx': 8, 'cc': 3, 'fz': 5}); B = make('vb', old, {'fx': 5, 'cc': 2, 'fz': 2}); ok = 1
def inplace(t, X):
    r = {}
    for n in F.P:
        b = bytearray(t.place(n)[:len(X[2][n])]); w = bytearray(X[2][n])
        if n == 'fx':
            for o in struct.unpack('>2H', t.m.read(X[1]['fix_tab'] + 192 + 56, 4)): b[o:o + 16] = w[o:o + 16] = bytes(16)
        r[n] = bytes(b) == bytes(w)
    return r
def load(t, X): t.m.write(t.at, X[0]); t.sym = X[1]; t.m.write(F.W, bytes(2128)); t.on(True)
for a, b in ((A, B), (B, A)):
    t = F.T(a[0], a[1]); [t.stub(n) for n in F.P]; r0 = inplace(t, a); load(t, b); [t.stub(n) for n in F.P]; r1 = inplace(t, b); heads = {n: t.head(n)[2] for n in F.P}; t.m.w32(0x195b7f0 + 7300, 1280); t.m.w32(0x195b7f0 + 7304, 720); t.stub('fx'); q = [x for x in text(t.place('fx')) if 'MAD R' in x]
    print('first version in place', all(r0.values()), '-> other version loaded, work memory cleared: new programs in place', r1, 'registers', heads, 'numbers follow', '0.0002578125' in q[0]); ok &= all(r0.values()) and all(r1.values()) and '0.00025781' in q[0]; t.m.close()
print('ALL RIGHT' if ok else 'WRONG'); shutil.rmtree(V)
