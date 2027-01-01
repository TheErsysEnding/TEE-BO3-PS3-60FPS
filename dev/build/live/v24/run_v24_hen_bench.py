"""Full apples-to-apples Version 24 (bo3zmt45s) benchmark on PS3HEN (.111, 500/650 Stock)
on Shadows of Evil (Round 20 full horde):
1. Verify .111 in XMB -> upload tee_bo3_auto_r4.sprx + Zombies 24 NPDRM Mess-EBOOT
2. Launch BO3 -> LOKAL SPIELEN -> Shadows of Evil -> Round 20 (same round20() as .101!)
3. Run exact crowdbase 4 (calm + Minigun fire) + crowdbase_hard 4 (Immortal Horde) + maptour key spots!
4. Clean exit to XMB -> ALWAYS restore clean release Zombies 24 Zum Spielen/EBOOT.BIN & delete temp SPRX."""
import ftplib
import http.client
import io
import os
import re
import struct
import sys
import time
import urllib.request

sys.path.insert(0, '@BO3@/src')
sys.stdout.reconfigure(encoding='utf8', errors='replace', line_buffering=True)
os.environ['BUILD'] = 'bo3zmt45s'

# Monkey-patch ps3.IP to .111 ONLY in memory (never touch build/konsole.txt!)
import ps3
IP = '@PS3_HEN@'
ps3.IP = IP
_orig_ftp = ps3.ftp
def _hen_ftp():
    ps3.pause()
    f = ftplib.FTP()
    f.encoding = 'latin-1'
    f.connect(IP, 21, timeout=25)
    f.login('anonymous', 'a@b')
    f.voidcmd('TYPE I')
    return f
ps3.ftp = _hen_ftp
def _hen_again(f):
    try: f.close()
    except Exception: pass
    ps3.pause(3)
    f.__init__()
    f.encoding = 'latin-1'
    f.connect(IP, 21, timeout=25)
    f.login('anonymous', 'a@b')
    f.voidcmd('TYPE I')
ps3.again = _hen_again

import remote
remote.IP = IP
remote.ftp = _hen_ftp
remote.again = _hen_again

import gscvar, give, hold, crowd, onehit
from scrhash import h

LOG_PATH = '@BO3@/logs/v24_hen_soe_bench.log'
LOG = open(LOG_PATH, 'w', encoding='utf8', newline='\n')

def log(s):
    t = time.strftime('%T ') + s
    print(t, flush=True)
    LOG.write(t + '\n')
    LOG.flush()

def state():
    h_txt = urllib.request.urlopen(f'http://{IP}/cpursx.ps3', timeout=15).read().decode('latin-1', 'ignore')
    t = re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', h_txt))
    m = re.search(r'MEM:.*', t)
    return m.group(0)[:160] if m else t[-160:]

def restore_clean():
    log('=== RESTORING CLEAN RELEASE v24 EBOOT ON HEN .111 ===')
    try:
        if '(XMB)' not in state():
            urllib.request.urlopen(f'http://{IP}/xmb.ps3\x24exit', timeout=15).read()
            for _ in range(25):
                time.sleep(2)
                if '(XMB)' in state():
                    break
        time.sleep(3)
        f = _hen_ftp()
        eboot = '@BO3@/PS3/Zombies 24 Zum Spielen/EBOOT.BIN'
        with open(eboot, 'rb') as fp:
            f.storbinary('STOR /dev_hdd0/game/BLES02166/USRDIR/EBOOT.BIN', fp, 32768)
        time.sleep(1)
        rsz = f.size('/dev_hdd0/game/BLES02166/USRDIR/EBOOT.BIN')
        for tmp in ['tee_bo3_auto.sprx', 'tee_bo3_auto.txt', 'tee_auto.txt', 'tee_auto_ok.txt', 'tee_shot.raw', 'tee_dump.bin', 'tee_load.bin']:
            try: f.delete('/dev_hdd0/tmp/' + tmp)
            except Exception: pass
        f.quit()
        log(f'RESTORED CLEAN v24 EBOOT: {rsz} MATCH={rsz == os.path.getsize(eboot)} STATE={state()[:60]}')
    except Exception as e:
        log(f'RESTORE ERROR: {e}')

def heal_horde(f):
    zs = [i for i, t, hp0, hp, p, o in onehit.zeds(f) if t == 18 and (hp >> 16) > 0]
    if zs:
        cmds = [f'w32 {onehit.E + onehit.SE * i + 540:x} 7fff7fff' for i in zs[:32]]
        remote.send(f, '; '.join(cmds), 15, 1)
    return len(zs)

def main():
    log('=== V24 APPLES-TO-APPLES BENCHMARK ON PS3HEN (.111, 500/650 STOCK, SHADOWS OF EVIL) ===')
    s0 = state()
    log('Initial state: ' + s0)
    assert '(XMB)' in s0, f'Expected XMB, got {s0}'

    # 1. Upload Mess-EBOOT + retail-signed SPRX
    f = _hen_ftp()
    sprx = '@BO3@/PS3/dev_hdd0-tmp/tee_bo3_auto_r4.sprx'
    eboot = '@BO3@/PS3/Zombies 24 NPDRM Mess-EBOOT/EBOOT.BIN'
    for fn in ['tee_bo3_auto.txt', 'tee_auto.txt', 'tee_auto_ok.txt']:
        try: f.delete('/dev_hdd0/tmp/' + fn)
        except Exception: pass
    with open(sprx, 'rb') as fp:
        f.storbinary('STOR /dev_hdd0/tmp/tee_bo3_auto.sprx', fp, 32768)
    time.sleep(1)
    with open(eboot, 'rb') as fp:
        f.storbinary('STOR /dev_hdd0/game/BLES02166/USRDIR/EBOOT.BIN', fp, 32768)
    time.sleep(1)
    assert f.size('/dev_hdd0/tmp/tee_bo3_auto.sprx') == os.path.getsize(sprx)
    assert f.size('/dev_hdd0/game/BLES02166/USRDIR/EBOOT.BIN') == os.path.getsize(eboot)
    f.quit()
    log('Uploaded HEN Mess-EBOOT + retail SPRX (MATCH=True)')

    # 2. Launch BO3 (cursor stays on BO3 disc icon after clean exit!)
    time.sleep(4)
    c = http.client.HTTPConnection(IP, 80, timeout=15)
    c.request('GET', '/pad.ps3?cross')
    c.getresponse().read(); c.close()
    log('Pressed Cross to launch BO3, waiting 48s...')
    time.sleep(48)
    assert '(XMB)' not in state(), 'BO3 did not launch!'

    f = _hen_ftp()
    # Enter menu -> down x3 to LOKAL SPIELEN -> Cross -> Cross (confirm Lokal) -> Cross (Spiel starten, default Shadows of Evil!)
    log('Entering Title -> LOKAL SPIELEN -> Shadows of Evil (offline)...')
    log('Title: ' + remote.send(f, 'take 1; wait 500; pad 200 4000; wait 18000; where', 40).strip()[-80:])
    log('To Lokal: ' + remote.send(f, 'pad 120 0040; wait 400; pad 120 0040; wait 400; pad 120 0040; wait 600; pad 150 4000; wait 3500; pad 150 4000; wait 4500; pad 150 4000; wait 4500; pad 150 4000; wait 44000; where', 80).strip()[-100:])
    a = remote.send(f, 'pad 1500 4000; wait 4000; god 1; dvar 2c38ae0 1; dvar 19083c4 1; tp 857 -5331 128 0 0; wait 1500; where', 30)
    log('In Shadows of Evil R1 (zombies paused): ' + a.strip()[-140:])
    assert 'client 018c42e8' in a, f'Not in match: {a}'

    # 3. Dump script vars & jump to Round 20 (exact same as autorun.py round20!)
    a = remote.send(f, 'r32 1103980 1; r32 1103900 1', 20)
    base = int(a.split('01103980: ')[1][:8], 16)
    log(f'GSC var table: {hex(base)}')
    time.sleep(1)
    remote.send(f, f'dump {base:x} {gscvar.N * gscvar.SZ:x}', 45)
    time.sleep(2)
    d = ps3.httpget(ps3.T + 'tee_dump.bin')
    assert d and len(d) == gscvar.N * gscvar.SZ, f'Incomplete dump: {len(d or b"")}'
    open('@BO3@/logs/zm6/hen_auto.var', 'wb').write(struct.pack('>I', base) + d)
    V = gscvar.Vars('hen_auto')
    vr = [x for x in V.named('round_number') if x['type'] == 7][0]['addr']
    vt = [x for x in V.named('zombie_total') if x['type'] == 7][0]['addr']
    crowd._v['round_number'] = vr
    crowd._v['zombie_total'] = vt
    log(f'round_number={hex(vr)}, zombie_total={hex(vt)} -> jumping to Round 20...')
    a = remote.send(f, f'w32 {vr:x} 13; w32 {vt:x} 0; wait 14000; r32 {vr:x} 1; r32 {vt:x} 1; dvar 19083c4 0; tp 857 -5331 128 0 0; god 1; wait 1000', 40)
    log('Round 20 set: ' + a.strip()[-160:])
    log('Waiting 46s for full Round 20 horde to spawn...')
    a = remote.send(f, 'wait 46000; where', 62)
    log('Horde ready: ' + a.strip()[-120:])

    # 4. Load minigun & run EXACT crowdbase 4 (500/650 Stock on HEN)
    log('=== CROWDBASE 4 ON HEN (.111, 500/650 STOCK, SHADOWS OF EVIL) ===')
    g = give.load(f, 'minigun')
    log(f'Minigun loader @ {hex(g)}')
    R = {0: [], 1: []}
    for i in range(4):
        remote.send(f, crowd.prep(10) + f'scall {g:x}; wait 700; {crowd.HOME}', 30, 2)
        for k in (0, 1):
            a = remote.send(f, (f'{crowd.HOME}; {hold.cmd(f, 0x800)}; ' if k else f'{crowd.HOME}; ') + 'mark a; wait 3000; mark b; ' + (hold.cmd(f, 0) + '; ' if k else '') + 'where', 25, 1, 5)
            (n0, t0), (n1, t1) = [(int(x[1]), int(x[2])) for x in re.finditer(r'mark [ab] n=(\d+) t=(\d+)', a)]
            ms = (t1 - t0) / (n1 - n0)
            R[k].append(ms)
            log(f'  {i+1} {"mit Feuer" if k else "ohne     "} {ms:5.1f} ms = {1000/ms:5.1f} FPS')
    for k, lbl in ((0, 'ohne'), (1, 'mit Feuer')):
        m = sum(R[k]) / len(R[k])
        log(f'  {lbl:10s} Mittel {m:5.1f} ms = {1000/m:5.1f} FPS')

    # 5. Run EXACT crowdbase_hard 4 (Immortal Horde, 0 kills, 500/650 Stock on HEN)
    log('=== CROWDBASE_HARD 4 ON HEN (.111, 500/650 STOCK, SHADOWS OF EVIL) ===')
    RH = {0: [], 1: []}
    for i in range(4):
        remote.send(f, crowd.prep(8) + f'scall {g:x}; wait 600; {crowd.HOME}', 30, 2)
        nz0 = heal_horde(f)
        a = remote.send(f, f'{crowd.HOME}; wait 200; mark a; wait 3000; mark b; where', 25, 1, 5)
        (n0, t0), (n1, t1) = [(int(x[1]), int(x[2])) for x in re.finditer(r'mark [ab] n=(\d+) t=(\d+)', a)]
        RH[0].append((t1 - t0) / (n1 - n0))
        log(f'  {i+1} ohne ({nz0:2d}z)        {RH[0][-1]:5.2f} ms = {1000/RH[0][-1]:5.1f} FPS')
        nz_f0 = heal_horde(f)
        a = remote.send(f, f'{crowd.HOME}; {onehit.CLIP}; wait 100; {hold.cmd(f, 0x800)}; mark a; wait 3500; mark b; {hold.cmd(f, 0)}; where', 30, 1, 6)
        (n0, t0), (n1, t1) = [(int(x[1]), int(x[2])) for x in re.finditer(r'mark [ab] n=(\d+) t=(\d+)', a)]
        RH[1].append((t1 - t0) / (n1 - n0))
        nz_f1 = len([idx for idx, t, hp0, hp, p, o in onehit.zeds(f) if t == 18 and (hp >> 16) > 0])
        log(f'  {i+1} HART ({nz_f0:2d}->{nz_f1:2d}z)    {RH[1][-1]:5.2f} ms = {1000/RH[1][-1]:5.1f} FPS')
    for k, lbl in ((0, 'ohne'), (1, 'HART Feuer')):
        m = sum(RH[k]) / len(RH[k])
        log(f'  {lbl:14s} Mittel {m:5.2f} ms = {1000/m:5.1f} FPS')

    # 6. Detailed GPU + SPE + PPU profile under Immortal-Horde fire on HEN!
    remote.send(f, crowd.prep(6) + f'scall {g:x}; wait 500; {crowd.HOME}', 25, 2)
    heal_horde(f)
    remote.send(f, f'gpu 1; wait 400; {crowd.HOME}; {onehit.CLIP}; {hold.cmd(f, 0x800)}; mark hf_hen_500; wait 4000; mark ende; {hold.cmd(f, 0)}; gpu 0; where', 35, 2)
    time.sleep(2)
    raw = ps3.get(f, ps3.T + 'tee_bo3_auto.txt').decode('utf-8', 'ignore')
    for blk in reversed(raw.split('\n=== ')[1:]):
        if 'PHASE hf_hen_500' in blk.splitlines()[0]:
            log('--- hf_hen_500 ---')
            for ln in ('=== ' + blk).splitlines():
                if any(k in ln for k in ('=== ', 'FPS ', 'SPE ', 'RSX', '3D gesamt', '2D/HUD', 'Schatten', '3cd710 b', 'LIT_BSP', 'LIT_STATIC_MODEL', 'LIT ', 'TRANS', 'EMISSIVE_FX', 'NACHBEARBEITUNG', 'P ')):
                    log('  ' + ln)
            break
    f.quit()
    log('HEN_SOE_BENCH_ALL_DONE')

if __name__ == '__main__':
    try:
        main()
    finally:
        restore_clean()
        LOG.close()
