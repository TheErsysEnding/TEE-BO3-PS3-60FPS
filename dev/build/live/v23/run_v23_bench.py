"""Upload Version 23 RC1 (bo3zmt44s) to .101 (XMB verified), remount BO3, then run:
1. autorun.py hold 500
2. v20check + v23check + screenshot (v23_500_easy0)
3. crowdbase 4 @ 500/650
4. maptour v23_500
5. clock 700
6. crowdbase 4 @ 700/850 + v23check (post-fire pool peak check!) + screenshot (v23_700_easy0)
7. maptour v23_700
Leaves game running at 700/850 for immediate A/B or soak!"""
import os, sys, time, hashlib, subprocess
sys.path.insert(0, '@BO3@/src')
sys.stdout.reconfigure(encoding='utf8', errors='replace', line_buffering=True)
from ps3 import ftp, state, httpget, get

os.environ['BUILD'] = 'bo3zmt44s'
LOG = open('@BO3@/logs/v23_t44_bench.log', 'w', encoding='utf8', newline='\n')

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

# 1. Verify XMB on .101
st = state()
log(f'PS3 .101 state: {st}')
assert '(XMB)' in st, f'Refusing upload: not in XMB! state={st}'

# 2. Upload Zombies23RC1/EBOOT.BIN if needed and verify SHA-256
local_eb = '@BO3@/PS3/Zombies23RC1/EBOOT.BIN'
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
h_remote = hashlib.sha256(rb).hexdigest()
log(f'Verify remote EBOOT: len={len(rb)} MATCH={h_local == h_remote}')
assert h_local == h_remote, 'EBOOT SHA-256 mismatch!'

# 3. Remount BO3 disc image
log('Remounting BO3 via webMAN...')
httpget('/mount_ps3/dev_hdd0/GAMES/BLES02166-%5BCall%20of%20Duty%20Black%20Ops%20III%5D')
time.sleep(5)

# 4. Boot to Round 20 @ 500/650
run([sys.executable, '@BO3@/src/autorun.py', 'hold', '500'], 'hold_500')
time.sleep(3)

# 5. Check all parts & take screenshot @ 500/650
run([sys.executable, '@BO3@/src/v20check.py', '@BO3@/build/live/t44.json'], 'v20check_500')
run([sys.executable, '@BO3@/build/live/v23/v23check.py'], 'v23check_500')
from remote import send, picture
f = ftp()
send(f, 'tp 857 -5331 128 0 0; wait 1500; shot', 20, 2)
time.sleep(2)
log('Screenshot 500: ' + str(picture(f, 'v23_500_easy0')))
f.quit()

# 6. Crowdbase 4 @ 500/650
run([sys.executable, '@BO3@/src/crowdbase.py', '4'], 'crowdbase_500')
time.sleep(2)
run([sys.executable, '@BO3@/build/live/v23/v23check.py'], 'v23check_after_fire_500')

# 7. Map-Tour @ 500/650
run([sys.executable, '@BO3@/src/maptour.py', 'v23_500'], 'maptour_500')
time.sleep(3)

# 8. Clock 700/850 -> Crowdbase 4 + Screenshot + Map-Tour
run([sys.executable, '@BO3@/src/autorun.py', 'clock', '700'], 'clock_700')
time.sleep(4)
run([sys.executable, '@BO3@/src/crowdbase.py', '4'], 'crowdbase_700')
time.sleep(2)
run([sys.executable, '@BO3@/build/live/v23/v23check.py'], 'v23check_after_fire_700')
f = ftp()
send(f, 'tp 857 -5331 128 0 0; wait 1500; shot', 20, 2)
time.sleep(2)
log('Screenshot 700: ' + str(picture(f, 'v23_700_easy0')))
f.quit()
run([sys.executable, '@BO3@/src/maptour.py', 'v23_700'], 'maptour_700')

log('V23_BENCH_ALL_DONE')
LOG.close()
