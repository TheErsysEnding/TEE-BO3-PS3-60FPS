"""Stage A for Version 23 RC1 (bo3zmt44s):
1. Clean quit to XMB
2. autorun.py hold 700
3. v20check (zm_t44.parts.json) + v23check (anw/glow1/down/schatten)
4. crowdbase 4 @ 700/850 + v23check post-fire + screenshot v23_700_easy0
5. maptour v23_700 (8 safe unlocked Spawn/Alley spots)
Leaves game running at 700/850 ready for immediate 15m soak!"""
import os, sys, time, subprocess
sys.path.insert(0, '@BO3@/src')
sys.stdout.reconfigure(encoding='utf8', errors='replace', line_buffering=True)
from ps3 import ftp
from remote import send, picture

os.environ['BUILD'] = 'bo3zmt44s'
LOG = open('@BO3@/logs/v23_t44_bench.log', 'a', encoding='utf8', newline='\n')

def log(s):
    t = time.strftime('%T ') + s
    print(t, flush=True)
    LOG.write(t + '\n')
    LOG.flush()

def run(cmd, tag=''):
    log(f'>>> {tag}: {" ".join(cmd)}')
    p = subprocess.run(cmd, capture_output=True, text=True, encoding='utf8', errors='replace', env=os.environ.copy())
    if p.stdout:
        for ln in p.stdout.splitlines():
            log('  ' + ln)
    if p.stderr:
        for ln in p.stderr.splitlines():
            log('  [ERR] ' + ln)
    assert p.returncode == 0, f'Command failed rc={p.returncode}: {cmd}'
    return p.stdout

run([sys.executable, '@BO3@/src/autorun.py', 'quit'], 'quit_for_700')
time.sleep(3)
run([sys.executable, '@BO3@/src/autorun.py', 'hold', '700'], 'hold_700')
time.sleep(3)
run([sys.executable, '@BO3@/src/v20check.py', '@BO3@/build/patch/zm_t44.parts.json'], 'v20check_700')
run([sys.executable, '@BO3@/build/live/v23/v23check.py'], 'v23check_700_pre')
run([sys.executable, '@BO3@/src/crowdbase.py', '4'], 'crowdbase_700_clean')
time.sleep(2)
run([sys.executable, '@BO3@/build/live/v23/v23check.py'], 'v23check_700_postfire')

f = ftp()
send(f, 'tp 857 -5331 128 0 0; wait 1500; shot', 20, 2)
time.sleep(2)
log('Screenshot 700: ' + str(picture(f, 'v23_700_easy0')))
f.quit()

run([sys.executable, '@BO3@/src/maptour.py', 'v23_700'], 'maptour_700_clean')
log('V23_STAGE_A_DONE')
LOG.close()
