"""Upload Version 24 RC1 (bo3zmt45s = v23 + pm_kn, 119 parts) to .101 (XMB verified), remount BO3, then run:
1. autorun.py hold 700
2. v20check (zm_t45.parts.json) + v23check (updated for t45) + screenshot v24_700_easy0
3. Standard crowdbase 4 @ 700/850
4. Immortal-Horde crowdbase_hard 4 @ 700/850 (incl. clip 1 8 8 CPU+SPE)
5. autorun.py clock 500
6. Standard crowdbase 4 @ 500/650
7. Immortal-Horde crowdbase_hard 4 @ 500/650 (incl. clip 1 8 8 CPU+SPE)
8. Clean exit to XMB (500/650)"""
import os, sys, time, hashlib, subprocess
sys.path.insert(0, '@BO3@/src')
sys.stdout.reconfigure(encoding='utf8', errors='replace', line_buffering=True)
from ps3 import ftp, state, httpget, get
from remote import send, picture

os.environ['BUILD'] = 'bo3zmt45s'
LOG = open('@BO3@/logs/v24_t45_bench.log', 'w', encoding='utf8', newline='\n')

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

st = state()
log(f'PS3 .101 state: {st}')
assert '(XMB)' in st, f'Refusing upload: not in XMB! state={st}'

local_eb = '@BO3@/PS3/Zombies24RC1/EBOOT.BIN'
remote_eb = '/dev_hdd0/game/BLES02166/USRDIR/EBOOT.BIN'
data = open(local_eb, 'rb').read()
h_local = hashlib.sha256(data).hexdigest()
f = ftp()
rb = get(f, remote_eb)
if hashlib.sha256(rb).hexdigest() != h_local:
    log(f'Uploading {local_eb} ({len(data)} bytes, sha256={h_local[:16]}...)')
    with open(local_eb, 'rb') as fp:
        f.storbinary('STOR ' + remote_eb, fp)
    time.sleep(1.5)
    rb = get(f, remote_eb)
else:
    log(f'Remote EBOOT already matches {h_local[:16]} ({len(rb)} bytes)')
f.quit()
assert hashlib.sha256(rb).hexdigest() == h_local, 'EBOOT SHA-256 mismatch!'
log('Verify remote EBOOT: MATCH=True')

if '--remount' in sys.argv:
    log('Remounting BO3 via webMAN...')
    httpget('/mount_ps3/dev_hdd0/GAMES/BLES02166-%5BCall%20of%20Duty%20Black%20Ops%20III%5D')
    time.sleep(15)

run([sys.executable, '@BO3@/src/autorun.py', 'hold', '700'], 'hold_700')
time.sleep(3)

run([sys.executable, '@BO3@/src/v20check.py', '@BO3@/build/patch/zm_t45.parts.json'], 'v20check_700')
run([sys.executable, '@BO3@/build/live/v23/v23check.py', '@BO3@/build/patch/zm_t45.parts.json'], 'v24check_700_pre')
f = ftp()
send(f, 'tp 857 -5331 128 0 0; wait 1500; shot', 20, 2)
time.sleep(2)
log('Screenshot 700: ' + str(picture(f, 'v24_700_easy0')))
f.quit()

run([sys.executable, '@BO3@/src/crowdbase.py', '4'], 'crowdbase_700')
time.sleep(2)
run([sys.executable, '@BO3@/src/crowdbase_hard.py', '4', 'v24_700'], 'hardfire_700')
time.sleep(2)
run([sys.executable, '@BO3@/build/live/v23/v23check.py', '@BO3@/build/patch/zm_t45.parts.json'], 'v24check_700_post')

run([sys.executable, '@BO3@/src/autorun.py', 'clock', '500'], 'clock_500')
time.sleep(4)
run([sys.executable, '@BO3@/src/crowdbase.py', '4'], 'crowdbase_500')
time.sleep(2)
run([sys.executable, '@BO3@/src/crowdbase_hard.py', '4', 'v24_500'], 'hardfire_500')
time.sleep(2)

run([sys.executable, '@BO3@/src/autorun.py', 'quit'], 'quit_clean')
log('V24_BENCH_ALL_DONE')
LOG.close()
