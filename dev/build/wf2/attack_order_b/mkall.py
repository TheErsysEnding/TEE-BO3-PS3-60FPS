"""mkall.py a | order : makes my complete part: sources of attack_order_a (jobs, memory, map change) or of order (only my changes) + rules.py -> cull/ and part/ in my folder, all paths point into my folder.
Then (WSL) cull/build.sh, then part/mkpart.py live and final. Nothing outside of attack_order_b is written.
mkall.py check : is the part still made of the newest sources?"""
import sys, os, subprocess, hashlib; sys.stdout.reconfigure(encoding='utf8', errors='replace'); W = '@BO3@/build/wf2/'; B = W + 'attack_order_b/'; sys.path.insert(0, B); import rules

if sys.argv[1:] == ['check']:
    import json; j = json.load(open(B + 'part/base.json')); H = lambda f: hashlib.sha256(open(f, 'rb').read()).hexdigest(); bad = [f for f in ('cull/cull.c', 'part/view.S', 'part/skin.S', 'part/draw.S', 'part/mkpart.py', 'part/build2.py') if H(W + j['sources'] + '/' + f) != j[f]] + ['rules.py'] * (H(B + 'rules.py') != j['rules.py']) + ['made: ' + f for f, h in j['made'].items() if H(B + 'part/' + f) != h]
    print('made of the newest sources of ' + j['sources'] if not bad else 'OLD, make it again (mkall.py): ' + ', '.join(bad)); sys.exit()
base = sys.argv[1] if len(sys.argv) > 1 else 'a'; N = {'a': 'attack_order_a', 'order': 'order'}[base]; S = W + N + '/'
def rd(f): return open(f, encoding='utf8', newline='').read()
def wr(f, t): assert '\r' not in t, f; os.makedirs(os.path.dirname(f), exist_ok=True); open(f, 'w', encoding='utf8', newline='\n').write(t)
def P(t):
    for x in ('part', 'cull'): t = t.replace('build/wf2/%s/%s' % (N, x), 'build/wf2/attack_order_b/%s' % x)
    return t
wr(B + 'cull/cull.c', rules.rules(rd(S + 'cull/cull.c'), S + 'cull/cull.c')); wr(B + 'cull/cull.ld', rd(S + 'cull/cull.ld')); wr(B + 'cull/build.sh', P(rd(S + 'cull/build.sh')))
for f in ('view.S', 'skin.S', 'draw.S', 'words.S', 'build2.py', 'mkpart.py'): t = P(rd(S + 'part/' + f)); assert N == 'order' or 'attack_order_a/part' not in t; wr(B + 'part/' + f, t)
r = subprocess.run(['wsl', '-e', 'sh', '-c', 'sh @BO3_WSL@/build/wf2/attack_order_b/cull/build.sh'], capture_output=True, text=True, stdin=subprocess.DEVNULL, env=dict(os.environ, MSYS_NO_PATHCONV='1')); print(r.stdout[-900:], r.stderr[-900:]); assert not r.returncode
for a in ('live', 'final'):
    r = subprocess.run([sys.executable, B + 'part/mkpart.py', a], capture_output=True, text=True, env=dict(os.environ, PYTHONIOENCODING='utf8')); print(r.stdout[-1500:], r.stderr[-1500:]); assert not r.returncode
r = subprocess.run([sys.executable, B + 'part/build2.py'], capture_output=True, text=True, env=dict(os.environ, PYTHONIOENCODING='utf8')); print(r.stdout[-400:], r.stderr[-400:]); assert not r.returncode      # part/out: job programs for the chain tests (culling program at 32a14000)
for f in ('cull/cull.c', 'cull/cull.bin', 'part/final/part.json', 'part/final/cull.bin', 'part/live/part.json', 'part/live/cull.bin', 'part/live/r_draw_lit.bin', 'part/live/r_model_skin.bin', 'part/view.S'): d = open(B + f, 'rb').read(); print('%-30s %7d %s' % (f, len(d), hashlib.sha256(d).hexdigest()[:16]))
import json; H = lambda f: hashlib.sha256(open(f, 'rb').read()).hexdigest()
json.dump({'sources': N, **{f: H(S + f) for f in ('cull/cull.c', 'part/view.S', 'part/skin.S', 'part/draw.S', 'part/mkpart.py', 'part/build2.py')}, 'rules.py': H(B + 'rules.py'), 'made': {f: H(B + 'part/' + f) for f in ('final/part.json', 'final/cull.bin', 'live/part.json', 'live/cull.bin', 'live/r_draw_lit.bin', 'live/r_model_skin.bin', 'view.S')}}, open(B + 'part/base.json', 'w', newline='\n'), indent=1)
import shutil                                                             # the two part descriptions also directly under attack_order_b/final and live, as attack_order_a has them (their paths lead to part/)
for x in ('final', 'live'): os.makedirs(B + x, exist_ok=True); shutil.copyfile(B + 'part/%s/part.json' % x, B + x + '/part.json')
print('base:', N)
