"""the exchange part without the switch (final patch: no TEST in the defs, 128 bytes of work memory)"""
import sys, struct, json, os, subprocess, shutil; sys.argv = ['x']; D0 = '@BO3@/build/wf2/attack_post/'; sys.path[:0] = [D0]
import t_fix as F, mkpart
V = D0 + 'ver/'; ELF = os.environ.get('ELF')                                      # ELF=path: the stub out of the finished patch instead of an own build
if ELF: import fromelf; A, F.W, C, S = fromelf.load(ELF)['fixp']; print('fixp out of the finished program: code %x, work memory %x' % (A, F.W))
else:
    os.makedirs(V, exist_ok=True); shutil.copy(D0 + 'fixp.S', V + 'nt.S')
    J = {'at': 'd3b200', 'work': '2c9b800', 'parts': {'nt': {'files': ['build/wf2/attack_post/ver/nt.S'], 'defs': {'FIXW': 'work+0'}, 'zero': 128, 'places': mkpart.FIXPL}}, 'variants': {'0': [], '1': ['nt']}}; open(V + 'nt.json', 'w', newline='\n').write(json.dumps(J))
    r = subprocess.run([sys.executable, '@BO3@/src/partlive.py', V + 'nt.json'], capture_output=True, text=True, env={**os.environ, 'BUILD': 'bo3zm19s', 'PYTHONIOENCODING': 'utf8'}); assert r.returncode == 0, r.stderr[-800:]
    C = open(V + 'nt.bin', 'rb').read(); S = F.symbols(V + 'nt.elf')
print('bytes of code and programs without the switch:', len(C)); ok = []
def say(x, g): ok.append(bool(g)); print(('ok    ' if g else 'WRONG ') + x)
t0 = F.T(on=False); t0.pic(); a0 = t0.pic(); t0.m.close(); t = F.T(C, S); m = t.m; m.write(F.W & ~0xfff, b'\xa5' * 0x3000); m.write(F.W, bytes(128)); guard = m.read(F.W + 128, 0x700); a1 = t.pic(); a2 = t.pic(); t.stub('cn'); P = F.P
say('all exchanged %s' % {n: t.what(n) for n in P}, all(t.what(n) == 'ours' for n in P)); d = [F.diff(x, y) for x, y in zip(a0, a2)]; say('commands differ only in the number of registers: %s' % d, all(not isinstance(q, str) and all(x[0].endswith('1d60') and int(x[1][0], 16) & 0xffffff == int(x[2][0], 16) & 0xffffff for x in q) for q in d))
say('nothing written behind the 128 bytes of work memory', m.read(F.W + 128, 0x700) == guard); say('nothing else written in the area of the programs', F.others_same(t))
m.w32(F.W, 1); [t.stub(n) for n in P for _ in range(12)]; say('word 0 = 1 has no effect', all(t.what(n) == 'ours' for n in P)); m.w32(F.W, 0)
for n in P: m.write(P[n][0], F.OLD[n]); m.write(F.HEAD[n], struct.pack('>I', P[n][2])); m.write(F.HEAD[n] + 14, b'\0\0')
[t.stub(n) for n in P]; say('loaded again: exchanged again', all(t.what(n) == 'ours' for n in P))
for n in P: b = bytearray(F.OLD[n]); b[24] ^= 1; m.write(P[n][0], bytes(b)); m.write(F.HEAD[n], struct.pack('>I', P[n][2])); m.write(F.HEAD[n] + 14, b'\0\0'); t.stub(n); ok.append(t.place(n) == bytes(b))
say('one bit different: left alone', all(ok[-4:])); m.close(); shutil.rmtree(V, ignore_errors=True); print('ALL RIGHT' if all(ok) else 'SOMETHING IS WRONG')
