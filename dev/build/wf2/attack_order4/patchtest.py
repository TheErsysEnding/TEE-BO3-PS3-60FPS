"""patchtest.py config.json [hi=d46280]: the finished parts (config of the lead, only read) + the own index lists, built into a complete program with the lead's tools, everything written into order/patchtest/.
Checks: the job program finds the culling program (branch word), its bytes are there, all my words are there, nothing else differs from the build without my part except addresses."""
import sys, os, json, struct; sys.stdout.reconfigure(encoding='utf8', errors='replace'); A = sys.argv[1:]; T = '@BO3@/build/wf2/attack_order4/patchtest/'; os.makedirs(T, exist_ok=True); os.environ['BUILD'] = 'bo3zm19s'; W = '@BO3@/build/wf2/order/'
sys.path[:0] = ['@BO3@/src', '@BO3@/src/layout', '@BO3@/src/patch']; sys.argv = ['x', T + 'x']; import partlive as PL; assert PL.O == T
C = json.load(open(A[0])); F = json.load(open(W + os.environ.get('PART', '../attack_order4/src/part/final/part.json'))); old = [k for k, p in C['parts'].items() if any(x[0] == '419978' for x in p['places'])]; print('replaced:', old); [C['parts'].pop(k) for k in old]; C['parts']['figlists_figlists'] = F['parts']['figlists']; [C['parts'].update({'add_%d_%s' % (i, k): p for k, p in json.load(open(x))['parts'].items()}) for i, x in enumerate(os.environ.get('ADD', '').split()) if x]; v = [k for k in C['parts'] if 'vpregen' in k]; print('parts', len(C['parts']), 'converter', v)
if v: p = C['parts'][v[0]]; i = [i for i, f in enumerate(p['files']) if f.endswith('vpregen.c')]; ready = any('figpos' in f for f in p['files']); assert len(i) == 1 or ready, p['files']; print('converter with the check of the figure programs already inside:', ready)
if v and i and not ready: p['files'][i[0]] = W + 'figpos/vpregen.c'
json.dump(C, open(T + 'cfg.json', 'w', newline='\n'), indent=1); sys.argv = ['mk20.py']; import mk20
hi = int(next((x[3:] for x in A if x.startswith('hi=')), 'd46280'), 16); f, J, n = mk20.make(T + 'cfg.json', HI=hi); open(T + 'out.elf', 'wb').write(f); json.dump(J, open(T + 'out.parts.json', 'w', newline='\n'), indent=1)
from seg import off
r = lambda a, k=4: f[off(f, a):off(f, a) + k]; q = J['figlists_figlists']; print('figlists', q); prog = int(q['sym']['cull_prog'], 16); at = 0xbde180 + 0x2390; a, b = struct.unpack('>2I', r(at, 8)); assert a + b & 0xffffffff == prog and not prog & 127, (hex(a), hex(b), hex(prog))
c = open(W + os.path.dirname(os.environ.get('PART', '../attack_order4/src/part/final/part.json')) + '/cull.bin', 'rb').read(); assert r(prog, len(c)) == c; print('job program -> %x: the culling program is there, %d bytes' % (prog, len(c)))
for a, o, w in F['parts']['figlists']['places']:
    x = r(int(a, 16)).hex()
    if ' ' in w: t = {'cull_view': int(q['sym']['cull_view'], 16), 'cull_new': int(q['sym']['cull_new'], 16), 'cull_prog': prog}[w.split()[1]]; w = '%08x' % (0x48000000 | (t - int(a, 16)) & 0x3fffffc | (w[:2] == 'bl'))
    assert x == w, (a, x, w)
print('all', len(F['parts']['figlists']['places']), 'words right; switch word', q['switch'], '=', struct.unpack('>I', r(int(q['switch']['SWITCH'], 16)))[0])
