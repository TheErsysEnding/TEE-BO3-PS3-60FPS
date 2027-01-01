"""Zero-Overhead Map-Tour profiler for Shadows of Evil (offline test console .101).
Visits safe unlocked spots across Spawn, Alley & Junction (plus multi-angle views over open buildings/horde),
measures FPS, Main/Render ms, SPE load, RSX idle %, and per-pass RSX timestamps (gpu 1).
Usage:
  python maptour.py <name> [n_spots]
  python maptour.py --parse <rawfile> [outname]
"""
import sys, os, re, time
sys.path.insert(0, '@BO3@/src')
sys.stdout.reconfigure(encoding='utf8', errors='replace', line_buffering=True)

SPOTS = [
    ('Spawn_N',       (857,  -5331,  128,   0)),
    ('Spawn_E',       (857,  -5331,  128,  90)),
    ('Spawn_S',       (857,  -5331,  128, 180)),
    ('Spawn_W',       (857,  -5331,  128, 270)),
    ('Spawn_Over',    (1086, -5827,  170,  60)),
    ('Alley_Mid_N',   (1400, -5335,  128,   0)),
    ('Alley_Mid_S',   (1400, -5335,  128, 180)),
    ('Alley_Gate_E',  (1520, -5250,  132,  15)),
]

def gval(blk, pat):
    m = re.search(r'^\s*G\s+([\d.]+)\s+[\d.]+\s+[0-9a-f]+\s+' + pat, blk, re.M)
    return float(m.group(1)) if m else 0.0

def parse_phase(txt, phase_name):
    for blk in reversed(txt.split('\n=== ')[1:]):
        if f'PHASE {phase_name}' not in blk.splitlines()[0]:
            continue
        m = re.search(r'FPS\s+([\d.]+)\s+Bild ms: Mittel\s+([\d.]+)\s+min\s+([\d.]+)\s+max\s+([\d.]+)', blk)
        if not m:
            continue
        fps, avg, mn, mx = (float(m.group(i)) for i in range(1, 5))
        spe = re.search(r'SPE belegt\s+([\d.]+)', blk)
        rsx = re.search(r'RSX-Befehlspuffer leer\s+([\d.]+)%', blk)
        sz = re.search(r'P\s+([\d.]+)\s+[\d.]+\s+[\d.]+\s+Main\s+001e3d98', blk)
        rn = re.search(r'P\s+([\d.]+)\s+[\d.]+\s+[\d.]+\s+Render\s+003c7730', blk)
        jobs = re.findall(r'^J\s+([\d.]+)\s+[\d.]+\s+\S+\s+(\S+)', blk, re.M)
        top_jobs = ', '.join(f'{n}:{float(v):.1f}' for v, n in jobs[:3])
        return dict(
            fps=fps, avg=avg, mx=mx,
            spe=float(spe.group(1)) if spe else 0.0,
            rsx_idle=float(rsx.group(1)) if rsx else 0.0,
            sz=float(sz.group(1)) if sz else 0.0,
            rn=float(rn.group(1)) if rn else 0.0,
            g3d=gval(blk, r'3D gesamt'),
            gsun=gval(blk, r'Schatten 3dd758'),
            glmp=gval(blk, r'Schatten 3dc0dc'),
            gdepth=gval(blk, r'3cd710 b'),
            gfig=gval(blk, r'LIT_BSP\b'),
            gmod=gval(blk, r'LIT_STATIC_MODEL\b'),
            gbsp=gval(blk, r'LIT\b'),
            gtrn=gval(blk, r'TRANS\b'),
            gfx=gval(blk, r'EMISSIVE_FX\b'),
            gpost=gval(blk, r'NACHBEARBEITUNG'),
            top_jobs=top_jobs,
        )
    return None

def format_report(raw, spot_names):
    rows = []
    out_lines = []
    hdr = f'{"Spot":14s} {"FPS":5s} {"ms":5s} {"3D":5s} {"Sz":5s} {"SPE":4s} {"Idle":5s} {"Sun":4s} {"Lmp":4s} {"Dep":4s} {"Fig":4s} {"Mod":4s} {"BSP":4s} {"Trn":4s} {"FX":4s} {"Pst":4s}  TopSPE'
    out_lines.append(hdr)
    for sname in spot_names:
        d = parse_phase(raw, f'mt_{sname}')
        if not d:
            out_lines.append(f'{sname:14s} MISSING')
            continue
        rows.append((sname, d))
        out_lines.append(
            f'{sname:14s} {d["fps"]:5.1f} {d["avg"]:5.2f} {d["g3d"]:5.2f} {d["sz"]:5.2f} {d["spe"]:4.2f} {d["rsx_idle"]:4.1f}% '
            f'{d["gsun"]:4.2f} {d["glmp"]:4.2f} {d["gdepth"]:4.2f} {d["gfig"]:4.2f} {d["gmod"]:4.2f} {d["gbsp"]:4.2f} '
            f'{d["gtrn"]:4.2f} {d["gfx"]:4.2f} {d["gpost"]:4.2f}  {d["top_jobs"]}'
        )
    if rows:
        worst = sorted(rows, key=lambda kv: (-kv[1]['g3d'], kv[1]['fps']))[:5]
        out_lines.append('\n--- TOP 5 HEAVIEST SPOTS (by 3D GPU ms / FPS) ---')
        for sname, d in worst:
            lim = 'RSX' if d['g3d'] > d['sz'] + 1.0 and d['rsx_idle'] < 8.0 else 'CPU/SPE'
            out_lines.append(f'  {sname:14s}: {d["fps"]:5.1f} FPS ({d["avg"]:5.2f} ms) | 3D={d["g3d"]:.2f}ms (Pst={d["gpost"]:.2f}) Sz={d["sz"]:.2f}ms SPE={d["spe"]:.2f}/6 Idle={d["rsx_idle"]:.1f}% -> {lim}')
    return '\n'.join(out_lines)

if __name__ == '__main__':
    if len(sys.argv) >= 3 and sys.argv[1] == '--parse':
        raw = open(sys.argv[2], encoding='utf8').read()
        names = []
        for m in re.finditer(r'PHASE mt_(\S+)', raw):
            if m.group(1) not in names:
                names.append(m.group(1))
        rep = format_report(raw, names)
        print(rep)
        if len(sys.argv) >= 4:
            open(f'@BO3@/logs/maptour_{sys.argv[3]}.txt', 'w', encoding='utf8').write(rep)
        sys.exit(0)

    from ps3 import ftp, get, T
    from remote import send
    name = sys.argv[1] if len(sys.argv) > 1 else 'v23'
    nspots = int(sys.argv[2]) if len(sys.argv) > 2 else len(SPOTS)
    spots = SPOTS[:nspots]
    f = ftp()
    send(f, 'gpu 1; wait 500', 20, 1.5)
    for bi in range(0, len(spots), 5):
        batch = spots[bi:bi+5]
        L = []
        for sname, (x, y, z, yaw) in batch:
            L += [f'tp {x} {y} {z} 0 {yaw}', 'wait 2500', f'tp {x} {y} {z} 0 {yaw}', 'wait 600',
                  f'mark mt_{sname}', 'wait 4200', 'mark ende']
        send(f, '; '.join(L), 90, 2.0)
        time.sleep(3)
    send(f, 'gpu 0; tp 857 -5331 128 0 0; wait 500', 20, 1.5)
    time.sleep(3)
    raw = get(f, T + 'tee_bo3_auto.txt').decode('utf-8', 'ignore')
    f.quit()
    os.makedirs('@BO3@/logs', exist_ok=True)
    open(f'@BO3@/logs/maptour_{name}_raw.txt', 'w', encoding='utf8').write(raw)
    rep = format_report(raw, [s[0] for s in spots])
    open(f'@BO3@/logs/maptour_{name}.txt', 'w', encoding='utf8').write(rep)
    print(rep)
