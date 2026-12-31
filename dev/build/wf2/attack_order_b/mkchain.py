"""mkchain.py [names...]: copies order's test programs (only read) into attack_order_b/chain, with paths to my part, and translates + compiles the changed job programs: cull (culling program alone), skin (final job program + culling program), sklive (the files of part/live)"""
import os, sys, glob, subprocess; sys.stdout.reconfigure(encoding='utf8', errors='replace'); W = '@BO3@/build/wf2/'; O, B, Z = W + 'order/', W + 'attack_order_b/', W + 'attack_order_b/chain/'
def P(t):
    t = t.replace("sys.path.insert(0,'@BO3@/build/wf2/order')", "sys.path.insert(0,'%s')" % Z[:-1]).replace("sys.path.insert(0, '@BO3@/build/wf2/order')", "sys.path.insert(0,'%s')" % Z[:-1])
    return t.replace('build/wf2/order/sim', 'build/wf2/attack_order_b/chain/sim').replace('build/wf2/order', 'build/wf2/attack_order_b').replace('/tmp/order_', '/tmp/aobc_').replace('\r', '')
os.makedirs(Z + 'sim', exist_ok=True)
for f in glob.glob(O + '*.py'):
    n = os.path.basename(f); t = open(f, encoding='utf8', newline='').read()
    if n != 'rd.py': t = P(t)                                                  # rd.py reads the big tables of the recorded pictures out of order's folder
    open(Z + n, 'w', encoding='utf8', newline='\n').write(t.replace('\r', ''))
for n in ('jobsim.c', 'spusim.h', 'spusim.py', 'mk.sh', 'mkbig.py', 'ln.sh'): open(Z + 'sim/' + n, 'w', encoding='utf8', newline='\n').write(P(open(O + 'sim/' + n, encoding='utf8', newline='').read()))
J = {'cull': ['cull/cull.bin@1d000'], 'skin': ['part/out/r_model_skin.bin@4000', 'cull/cull.bin@1d000'], 'sklive': ['part/live/r_model_skin.bin@4000', 'part/live/cull.bin@1d000']}
for n in sys.argv[1:]:
    r = subprocess.run([sys.executable, Z + 'sim/spusim.py', Z + 'sim/%s.c' % n] + [B + x for x in J[n]], capture_output=True, text=True); print(n, r.stdout.strip()[-120:], r.stderr[-300:])
    r = subprocess.run(['wsl', '-e', 'sh', '@BO3_WSL@/build/wf2/attack_order_b/chain/sim/mk.sh', n], capture_output=True, text=True, stdin=subprocess.DEVNULL, env=dict(os.environ, MSYS_NO_PATHCONV='1')); print(n, r.stdout.strip()[-80:], r.stderr[-300:], flush=True)
