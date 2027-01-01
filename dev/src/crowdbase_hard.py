"""crowdbase_hard.py [rounds] [tag]: Immortal-Horde continuous Minigun fire stress benchmark!
Locks ALL living zombie entities' health to 32767 (0x7fff7fff) right before each 3.5s burst
so ZERO zombies die during the spray -> 100% sustained worst-case blood-overdraw + hit-interaction load!
Also runs a 4.5s gpu-1 + SPE + PPU profiling phase under immortal-horde fire and a clip 1 8 8 (CPU+SPE only) phase."""
import sys, os, re, time, struct
sys.path.insert(0, '@BO3@/src')
sys.stdout.reconfigure(encoding='utf8', errors='replace', line_buffering=True)
A = sys.argv[1:]
sys.argv = ['x']
from remote import send, picture
from ps3 import ftp, get, T
import hold, give, crowd, onehit

def heal_horde(f):
    zs = [i for i, t, h, hp, p, o in onehit.zeds(f) if t == 18 and (hp >> 16) > 0]
    if zs:
        cmds = [f'w32 {onehit.E + onehit.SE * i + 540:x} 7fff7fff' for i in zs[:32]]
        send(f, '; '.join(cmds), 15, 1)
    return len(zs)

def parse_phase(raw, phase_name):
    for blk in reversed(raw.split('\n=== ')[1:]):
        if f'PHASE {phase_name}' not in blk.splitlines()[0]:
            continue
        return '=== ' + blk
    return None

if __name__ == '__main__':
    rounds = int(A[0]) if A else 4
    tag = A[1] if len(A) > 1 else 'v23'
    f = ftp()
    g = give.load(f, 'minigun')
    R = {0: [], 1: []}
    try:
        for i in range(rounds):
            # Prep horde once per round & lock all zombie HP to 32767!
            send(f, crowd.prep(8) + f'scall {g:x}; wait 600; {crowd.HOME}', 30, 2)
            nz_pre = heal_horde(f)
            # Calm
            a = send(f, f'{crowd.HOME}; wait 200; mark a; wait 3000; mark b; where', 25, 1, 5)
            (n0, t0), (n1, t1) = [(int(x[1]), int(x[2])) for x in re.finditer(r'mark [ab] n=(\d+) t=(\d+)', a)]
            R[0].append((t1 - t0) / (n1 - n0))
            print(f'{i+1} ohne ({nz_pre:2d}z)        {R[0][-1]:5.2f} ms = {1000/R[0][-1]:5.1f} FPS', flush=True)

            # Immortal-horde continuous fire (3.5s)
            nz_f0 = heal_horde(f)
            a = send(f, f'{crowd.HOME}; {onehit.CLIP}; wait 100; {hold.cmd(f, 0x800)}; mark a; wait 3500; mark b; {hold.cmd(f, 0)}; where', 30, 1, 6)
            (n0, t0), (n1, t1) = [(int(x[1]), int(x[2])) for x in re.finditer(r'mark [ab] n=(\d+) t=(\d+)', a)]
            R[1].append((t1 - t0) / (n1 - n0))
            nz_f1 = len([idx for idx, t, h, hp, p, o in onehit.zeds(f) if t == 18 and (hp >> 16) > 0])
            print(f'{i+1} HART ({nz_f0:2d}->{nz_f1:2d}z)    {R[1][-1]:5.2f} ms = {1000/R[1][-1]:5.1f} FPS', flush=True)

        for k, label in ((0, 'ohne'), (1, 'HART Feuer')):
            m = sum(R[k]) / len(R[k])
            print(f'{label:14s} Mittel {m:5.2f} ms = {1000/m:5.1f} FPS', flush=True)

        # Detailed GPU + PPU + SPE profile under sustained immortal-horde fire
        send(f, crowd.prep(6) + f'scall {g:x}; wait 500; {crowd.HOME}', 25, 2)
        nz_p = heal_horde(f)
        send(f, f'gpu 1; wait 400; {crowd.HOME}; {onehit.CLIP}; {hold.cmd(f, 0x800)}; mark hf_{tag}; wait 4000; mark ende; {hold.cmd(f, 0)}; gpu 0; where', 35, 2)
        time.sleep(2)
        # CPU+SPE only (clip 1 8 8) under immortal-horde fire
        heal_horde(f)
        send(f, f'clip 1 8 8; wait 300; {crowd.HOME}; {onehit.CLIP}; {hold.cmd(f, 0x800)}; mark hfcpu_{tag}; wait 4000; mark ende; {hold.cmd(f, 0)}; clip 0 0 0; where', 35, 2)
        time.sleep(2)
        raw = get(f, T + 'tee_bo3_auto.txt').decode('utf-8', 'ignore')
        os.makedirs('@BO3@/logs', exist_ok=True)
        for ph in (f'hf_{tag}', f'hfcpu_{tag}'):
            blk = parse_phase(raw, ph)
            if blk:
                print(f'\n--- {ph} (zombies={nz_p}) ---')
                for ln in blk.splitlines():
                    if any(k in ln for k in ('=== ', 'FPS ', 'SPE ', 'RSX', 'P ', 'J ', '3D gesamt', 'Schatten', '3cd710 b', 'LIT_BSP', 'LIT_STATIC', 'LIT', 'TRANS', 'EMISSIVE_FX', 'NACHBEARBEITUNG', '2D/HUD')):
                        print(ln)
                open(f'@BO3@/logs/hardfire_{ph}.txt', 'w', encoding='utf8').write(blk)
    finally:
        send(f, f'{hold.cmd(f, 0)}; gpu 0; clip 0 0 0', 15, 1)
        f.quit()
