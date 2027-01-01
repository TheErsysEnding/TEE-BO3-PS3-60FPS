"""Version 24 Research Probe on .101 (bo3zmt44s already installed):
1. autorun.py hold 500
2. boundsbench.py 10 0 500 (tests RSX hardware Depth Bounds early pixel cull!)
3. earlybench.py 10 0 500 (tests RSX hardware Early-Stencil / Early-Z block cull!)
4. crowdbase_hard.py 4 v23_500 (Immortal-Horde sustained fire + GPU/PPU/SPE + CPU-only profile @ 500/650!)
5. autorun.py clock 700
6. crowdbase_hard.py 4 v23_700 (Immortal-Horde sustained fire + GPU/PPU/SPE + CPU-only profile @ 700/850!)
7. autorun.py quit -> clean XMB 500/650"""
import os, sys, time, subprocess
sys.path.insert(0, '@BO3@/src')
sys.stdout.reconfigure(encoding='utf8', errors='replace', line_buffering=True)

os.environ['BUILD'] = 'bo3zmt44s'
LOG = open('@BO3@/logs/v24_probe.log', 'w', encoding='utf8', newline='\n')

def log(s):
    t = time.strftime('%T ') + s
    print(t, flush=True)
    LOG.write(t + '\n')
    LOG.flush()

def run(cmd, tag, must_pass=True):
    log(f'>>> {tag}: {" ".join(cmd)}')
    p = subprocess.run(cmd, capture_output=True, text=True, encoding='utf8', errors='replace', env=os.environ.copy())
    if p.stdout:
        for ln in p.stdout.splitlines():
            log('  ' + ln)
    if p.stderr:
        for ln in p.stderr.splitlines():
            log('  [ERR] ' + ln)
    if must_pass:
        assert p.returncode == 0, f'FAILED {tag} rc={p.returncode}'
    return p.returncode

run([sys.executable, '@BO3@/src/autorun.py', 'hold', '500'], 'hold_500')
time.sleep(3)

run([sys.executable, '@BO3@/build/wf2/fx/cntb/boundsbench.py', '10', '0', '500'], 'boundsbench_500', must_pass=False)
time.sleep(3)

run([sys.executable, '@BO3@/build/wf2/mem/earlybench.py', '10', '0', '500'], 'earlybench_500', must_pass=False)
time.sleep(3)

run([sys.executable, '@BO3@/src/crowdbase_hard.py', '4', 'v23_500'], 'hardfire_500')
time.sleep(3)

run([sys.executable, '@BO3@/src/autorun.py', 'clock', '700'], 'clock_700')
time.sleep(4)

run([sys.executable, '@BO3@/src/crowdbase_hard.py', '4', 'v23_700'], 'hardfire_700')
time.sleep(3)

run([sys.executable, '@BO3@/src/autorun.py', 'quit'], 'quit_clean')
log('V24_PROBE_DONE')
LOG.close()
