"""Live A/B benchmark on .101 (bo3zmt44s): SPE job-queue kernel base (b0a100) vs pm_take (d66000) vs pm_kn (d68800).
Measures:
1. e46828 queue-pop rate (verifies SPEs switched kernel & eliminated blocked-job spin requeues!)
2. Interleaved Immortal-Horde Hard-Fire FPS + SPE starvation % + Main Szene ms at:
   - 700/850 real picture (clip 0)
   - 700/850 pure CPU+SPE (clip 1 8 8)
   - 500/650 Stock real picture (clip 0)
Safely restores base kernel and quits cleanly to XMB (500/650) at end."""
import os, sys, re, time, subprocess
NO_BOOT = '--no-boot' in sys.argv
sys.path.insert(0, '@BO3@/src')
sys.stdout.reconfigure(encoding='utf8', errors='replace', line_buffering=True)
os.environ['BUILD'] = 'bo3zmt44s'

from ps3 import ftp, get, T
from remote import send
import ldfile, hold, give, crowd, onehit

AT_TAKE = 0xd66000
AT_KN   = 0xd68800
LOG = open('@BO3@/logs/v24_pm_kernel_ab.log', 'w', encoding='utf8', newline='\n')

def log(s):
    t = time.strftime('%T ') + s
    print(t, flush=True)
    LOG.write(t + '\n')
    LOG.flush()

def run_sub(cmd):
    p = subprocess.run(cmd, capture_output=True, text=True, encoding='utf8', errors='replace', env=os.environ.copy())
    for ln in (p.stdout or '').splitlines():
        log('  ' + ln)
    assert p.returncode == 0, f'failed {cmd}: {p.stderr}'

def heal_horde(f):
    zs = [i for i, t, h, hp, p, o in onehit.zeds(f) if t == 18 and (hp >> 16) > 0]
    if zs:
        cmds = [f'w32 {onehit.E + onehit.SE * i + 540:x} 7fff7fff' for i in zs[:32]]
        send(f, '; '.join(cmds), 15, 1)
    return len(zs)

def switch_kernel(f, addr, pulse=True):
    if pulse:
        a = send(f, 'r32 e46980 1', 10, 1)
        m = re.search(r'^00e46980: ([0-9a-f]{8})', a, re.M)
        w = m.group(1) if m else '003c0000'
        send(f, f'w32 e474a4 {addr:x}; wait 50; w32 e46980 0; wait 15; w32 e46980 {w}; wait 1500', 15, 1)
    else:
        send(f, f'w32 e474a4 {addr:x}; wait 2000', 15, 1)

def read_pops_per_sec(f, label, addr):
    switch_kernel(f, addr, pulse=True)
    a0 = send(f, 'r32 e46828 2', 10, 1)
    time.sleep(1.5)
    a1 = send(f, 'r32 e46828 2', 10, 1)
    m0 = re.search(r'^00e46828: ([0-9a-f]{8}) ([0-9a-f]{8})', a0, re.M)
    m1 = re.search(r'^00e46828: ([0-9a-f]{8}) ([0-9a-f]{8})', a1, re.M)
    assert m0 and m1, (a0, a1)
    t0, t1 = int(m0[2], 16), int(m1[2], 16)
    dt = (t1 - t0) & 0xffffffff
    log(f'  [{label:4s}] queue e46810 taken in ~1.5s = {dt:7d} ({dt/1.5:8.0f}/s)')
    return dt

def parse_phase(raw, ph):
    for blk in reversed(raw.split('\n=== ')[1:]):
        if f'PHASE {ph}' in blk.splitlines()[0]:
            mf = re.search(r'FPS\s+([\d.]+)\s+Bild ms: Mittel\s+([\d.]+)', blk)
            ms = re.search(r'SPE frei, obwohl SPE-Arbeit wartet\s+([\d.]+)%.*Jobs wartend\s+([\d.]+)', blk)
            mr = re.search(r'RSX-Befehlspuffer leer\s+([\d.]+)%', blk)
            mz = re.search(r'P\s+([\d.]+)\s+[\d.]+\s+([\d.]+)\s+Main\s+001e3d98', blk)
            mg = re.search(r'P\s+([\d.]+)\s+[\d.]+\s+([\d.]+)\s+Server\s+005e8168', blk)
            return dict(
                fps=float(mf[1]) if mf else 0,
                ms=float(mf[2]) if mf else 0,
                starve=float(ms[1]) if ms else 0,
                qwait=float(ms[2]) if ms else 0,
                rsx_idle=float(mr[1]) if mr else 0,
                sz=float(mz[1]) if mz else 0,
                grun=float(mg[1]) if mg else 0,
            )
    return None

def bench_suite(f, g, tag, clip_cmd, rounds=4):
    log(f'=== SUITE {tag} ({clip_cmd}, {rounds} rounds x 3 kernels) ===')
    modes = [('base', 0xb0a100), ('take', AT_TAKE), ('kn', AT_KN)]
    res = {m: [] for m, _ in modes}
    send(f, clip_cmd, 15, 1)
    for r in range(rounds):
        order = modes if r % 2 == 0 else list(reversed(modes))
        send(f, crowd.prep(7) + f'scall {g:x}; wait 500; {crowd.HOME}', 25, 2)
        for name, addr in order:
            nz0 = heal_horde(f)
            switch_kernel(f, addr, pulse=True)
            ph = f'pm_{tag}_{name}_r{r}'
            a = send(f, f'{crowd.HOME}; {onehit.CLIP}; {hold.cmd(f, 0x800)}; mark {ph}; wait 3500; mark ende; {hold.cmd(f, 0)}; where', 30, 1.5, 6)
            M = [(int(x[1]), int(x[2])) for x in re.finditer(r'mark (?:' + ph + r'|ende) n=(\d+) t=(\d+)', a)]
            dt = (M[1][1] - M[0][1]) / max(M[1][0] - M[0][0], 1) if len(M) >= 2 else 0
            res[name].append((dt, ph))
            log(f'  r{r+1} {name:4s} ({nz0:2d}z): {dt:5.2f} ms = {1000/dt:5.1f} FPS')
    send(f, 'clip 0 0 0; wait 500', 15, 1)
    time.sleep(2)
    raw = get(f, T + 'tee_bo3_auto.txt').decode('utf-8', 'ignore')
    log(f'--- SUMMARY {tag} ---')
    for name, _ in modes:
        dts = [x[0] for x in res[name]]
        phs = [parse_phase(raw, x[1]) for x in res[name]]
        phs = [p for p in phs if p]
        m_dt = sum(dts) / len(dts)
        m_st = sum(p['starve'] for p in phs) / max(len(phs), 1)
        m_qw = sum(p['qwait'] for p in phs) / max(len(phs), 1)
        m_sz = sum(p['sz'] for p in phs) / max(len(phs), 1)
        m_ri = sum(p['rsx_idle'] for p in phs) / max(len(phs), 1)
        log(f'  {name:4s}: {m_dt:5.2f} ms = {1000/m_dt:5.1f} FPS | Sz={m_sz:5.2f}ms SPE_starve={m_st:4.1f}% qwait={m_qw:4.1f} RSX_idle={m_ri:4.1f}%')

if not NO_BOOT:
    log('Booting Round 20 @ 700/850...')
    run_sub([sys.executable, '@BO3@/src/autorun.py', 'hold', '700'])
    time.sleep(3)
else:
    log('Using already-running Round 20 @ 700/850...')

f = ftp()
try:
    chk = send(f, 'r32 e474a4 4; r32 d66000 4; r32 d68800 4', 15, 1)
    log('Pre-check: ' + chk.strip().replace('\n', ' | '))
    assert '00e474a4: 00b0a100' in chk, chk
    take_b = open('@BO3@/build/wf1/r2_server/pm/live/take.bin', 'rb').read()
    kn_b   = open('@BO3@/build/wf1/r2_server/pm/live/kn.bin', 'rb').read()
    log(f'Uploading take.bin ({len(take_b)}B -> {AT_TAKE:x}) and kn.bin ({len(kn_b)}B -> {AT_KN:x})')
    ldfile.load(f, [(AT_TAKE, take_b), (AT_KN, kn_b)])
    send(f, 'w32 e474b0 2780; wait 500', 15, 1)

    log('=== Queue Pop Verification (Calm) ===')
    for lbl, ad in (('base', 0xb0a100), ('take', AT_TAKE), ('kn', AT_KN)):
        read_pops_per_sec(f, lbl, ad)

    g = give.load(f, 'minigun')
    bench_suite(f, g, '700_real', 'clip 0 0 0', rounds=4)
    bench_suite(f, g, '700_cpu',  'clip 1 8 8', rounds=4)

    log('Switching to 500/650 Stock...')
    f.quit(); f = None
    run_sub([sys.executable, '@BO3@/src/autorun.py', 'clock', '500'])
    time.sleep(4)
    f = ftp()
    bench_suite(f, g, '500_real', 'clip 0 0 0', rounds=4)
finally:
    if f:
        try:
            send(f, f'{hold.cmd(f, 0)}; clip 0 0 0; w32 e474a4 b0a100; wait 500; w32 e474b0 1dc0', 15, 1)
        except Exception:
            pass
        f.quit()

log('Quitting cleanly to XMB...')
run_sub([sys.executable, '@BO3@/src/autorun.py', 'quit'])
log('V24_PM_KERNEL_AB_DONE')
LOG.close()
