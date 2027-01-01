"""Full Version 23 (bo3zmt44s) stability suite on .101:
1. Clean quit -> autorun.py hold 700
2. 15 min soak @ 700/850 (soak_v23_700.log)
3. Switch to 500/650 -> 15 min soak @ 500/650 (soak_v23_500.log)
4. Post-soak v20check + v23check
5. TEST 1: Death -> Game Over -> Lobby -> New Match + v23check
6. TEST 2: Cold Restart #1 + v20check + v23check
7. TEST 3: Cold Restart #2 + v20check + v23check
8. Clean exit to XMB (500/650)
"""
import os, sys, time, subprocess
sys.path.insert(0, '@BO3@/src')
sys.stdout.reconfigure(encoding='utf8', errors='replace', line_buffering=True)
from ps3 import ftp
from remote import send

os.environ['BUILD'] = 'bo3zmt44s'
LOG = open('@BO3@/logs/stab_restarts_t44.log', 'w', encoding='utf8', newline='\n')

def log(s):
    t = time.strftime('%T ') + s
    print(t, flush=True)
    LOG.write(t + '\n')
    LOG.flush()

def run(cmd):
    log('== ' + ' '.join(cmd))
    p = subprocess.run(cmd, capture_output=True, text=True, encoding='utf8', errors='replace', env=os.environ.copy())
    if p.stdout:
        for ln in p.stdout.splitlines():
            log(ln)
    if p.stderr:
        for ln in p.stderr.splitlines():
            log('[ERR] ' + ln)
    assert p.returncode == 0, f'FAILED rc={p.returncode}: {cmd}'
    return p.stdout

log('=== BOOT CLEAN FOR SOAK (700/850) ===')
run([sys.executable, '@BO3@/src/autorun.py', 'quit'])
time.sleep(5)
run([sys.executable, '@BO3@/src/autorun.py', 'hold', '700'])
time.sleep(3)

log('=== SOAK PHASE 1: 15 min @ 700/850 ===')
run([sys.executable, '@BO3@/src/soak.py', '15', 'v23_700'])

log('=== Switching to 500/650 ===')
run([sys.executable, '@BO3@/src/autorun.py', 'clock', '500'])
time.sleep(4)

log('=== SOAK PHASE 2: 15 min @ 500/650 ===')
run([sys.executable, '@BO3@/src/soak.py', '15', 'v23_500'])

log('=== POST-SOAK v20check + v23check ===')
run([sys.executable, '@BO3@/src/v20check.py', '@BO3@/build/patch/zm_t44.parts.json'])
run([sys.executable, '@BO3@/build/live/v23/v23check.py'])

log('=== TEST 1: Death -> Game Over -> Lobby -> New Match ===')
f = ftp()
a = send(f, 'god 0; wait 15000; where', 30, 3)
log('After god 0 (15s): ' + a.strip()[-200:])
# Wait for Game Over -> Lobby -> press X to start new match
b = send(f, 'wait 25000; pad 200 4000; wait 4000; pad 200 4000; wait 4000; pad 200 4000; wait 50000; where', 110, 5)
log('New match load: ' + b.strip()[-200:])
c = send(f, 'wait 5000; god 1; wait 1500; tp 857 -5331 128 0 0; wait 1500; where', 30, 2)
log('New match live: ' + c.strip()[-200:])
f.quit()
assert 'leveltime' in c, f'New match did not load! {c}'
log('DEATH -> NEW MATCH OK!')
run([sys.executable, '@BO3@/build/live/v23/v23check.py'])

for idx in (1, 2):
    log(f'=== TEST {idx+1}: Cold Restart #{idx} ===')
    run([sys.executable, '@BO3@/src/autorun.py', 'quit'])
    time.sleep(8)
    run([sys.executable, '@BO3@/src/autorun.py', 'start', '0'])
    run([sys.executable, '@BO3@/src/v20check.py', '@BO3@/build/patch/zm_t44.parts.json'])
    run([sys.executable, '@BO3@/build/live/v23/v23check.py'])

log('=== Clean exit to XMB (500/650) ===')
run([sys.executable, '@BO3@/src/autorun.py', 'quit'])
log('ALL_V23_STABILITY_OK')
LOG.close()
