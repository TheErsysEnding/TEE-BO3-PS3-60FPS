"""Runs a fixed list of phases on the console, fetches the log and compares them: phases.py stand,shoot,... rounds name"""
import sys, time, re; sys.path.insert(0, '@BO3@/src'); sys.stdout.reconfigure(encoding='utf8', errors='replace')
from ps3 import *; from remote import send, picture
HOME = 'tp 857 -5331 128 0 0'
def shoot(ms): return ['pad 100 0800', 'wait 700'] * (ms // 800)
PH = {'stand': lambda: ['wait 10400'], 'shoot': lambda: shoot(10400),
      'walk': lambda: ['pad 2600 0 128 0', 'pad 2600 0 128 255'] * 2,                      # forward, back, twice
      'turn': lambda: ['pad 10400 0 128 128 190 128'],                                    # turn slowly on the spot
      'freeze': lambda: ['dvar 19744d8 1', 'wait 10400', 'dvar 19744d8 0'],                # streaming frozen
      'freezeshoot': lambda: ['dvar 19744d8 1'] + shoot(10400) + ['dvar 19744d8 0'],
      # entity_offload_spu: queue of its work command (0xdff1a0+20): original e46890 = all 8 workers, last in line
      'qhi': lambda: ['w32 dff1b4 e46850', 'wait 10400', 'w32 dff1b4 e46890'],             # SPE only, first in line
      'qlo': lambda: ['w32 dff1b4 e46810', 'wait 10400', 'w32 dff1b4 e46890']}             # SPE only, normal
# queue experiments: jobs nobody waits for go to queues that only the helper thread serves (setup.py first); 0 = original
try: import json; SET = json.load(open('@BO3@/build/setup.json'))
except OSError: SET = {}
REC = {'snd': 0xe366b0, 'd2d': 0xdfef80, 'gc': 0xe0e980}
def queue(jobs, q): return lambda: ['w32 %x %x' % (REC[j] + 20, SET.get(q, 0)) for j in jobs] + ['wait 10400'] + ['w32 %x 0' % (REC[j] + 20) for j in jobs]
PH.update(sndlast=queue(['snd'], 'last'), sndown=queue(['snd'], 'own'), gclast=queue(['snd', 'gc'], 'last'), alllast=queue(['snd', 'gc', 'd2d'], 'last'))
# thread priorities (smaller = first; originals: render 1002, main 1009, server 1010, helper 1012): index as in the plugin's prio command
def prio(*P): return lambda: ['prio %d %d' % (i, v) for i, v, _ in P] + ['wait 10400'] + ['prio %d %d' % (i, o) for i, _, o in P]
PH.update(helphi=prio((20, 1008, 1012)), helpeq=prio((20, 1009, 1012)), srvlow=prio((4, 1013, 1010)), helprend=prio((20, 1002, 1012)))
# sound job (P6 of the patch) and streaming job to the async worker instead of the helper: one code word each, 38600002 = helper, 38600100 = async worker
def words(C, P=()): return lambda: (['code %x %x' % (a, n) for a, n, _ in C] + ['prio %d %d' % (i, v) for i, v, _ in P] + ['wait 500'], ['wait 5400'], ['prio %d %d' % (i, o) for i, _, o in P] + ['code %x %x' % (a, o) for a, _, o in C])
SND, STR = (0xdc3bd8, 0x38600100, 0x38600002), (0x431120, 0x38600100, 0x38600002)
PH.update(as1=words([SND]), as2=words([SND], [(20, 1008, 1012)]), as3=words([SND, STR], [(20, 1008, 1012)]), as4=words([SND, STR]), as5=words([SND], [(20, 1008, 1012), (21, 1011, 1015)]))
# settings of the game (build/dvars.json from dvars.py read), written straight into their values for one phase: before the mark, half a second to settle, then back
try: from dvars import load, enc; DV = load()
except OSError: DV = {}
MS = 5400
def dv(**S): return lambda: (['w32 %x %x' % (DV[n][0], enc(DV[n][1], v)) for n, v in S.items()] + ['wait 500'], ['wait %d' % MS], ['w32 %x %x' % (DV[n][0], DV[n][2]) for n in S])
PH.update(base=dv(), sun0=dv(sm_sunEnable=0), spot0=dv(sm_spotEnable=0), shad0=dv(sm_sunEnable=0, sm_spotEnable=0), lod2=dv(r_lodScaleRigid=2, r_lodScaleSkinned=2), lod4=dv(r_lodScaleRigid=4, r_lodScaleSkinned=4),
          lodh=dv(r_lodScaleRigid=.5, r_lodScaleSkinned=.5), lodr2=dv(r_lodScaleRigid=2), lods2=dv(r_lodScaleSkinned=2), dof0=dv(r_dof_enable=0), fog0=dv(r_fog=0), hero0=dv(r_heroLighting=0), dl0=dv(r_dlightLimit=0), full=dv(r_fullbright=1),
          hud0=dv(cg_draw2D=0), gun0=dv(cg_drawGun=0), ents0=dv(r_spotLightEntityShadows=0), smod0=dv(r_spotLightSModelShadows=0), slsh0=dv(r_spotLightShadows=0), maxl1=dv(sm_maxLights=1), maxl2=dv(sm_maxLights=2), occ0=dv(r_enableOccluders=0), maxl0=dv(sm_maxLights=0), zf=dv(r_zfar=2500), vs0=dv(r_vsync=0), max0=dv(com_maxfps=0), vsmax0=dv(r_vsync=0, com_maxfps=0), smooth0=dv(com_smoothframes=0)) if DV else None
# leaving out drawing steps (builds with "gpu" steps): phase name noNN = step NN of the list in build/bo3zmg.json, noA+B = several; swNAME=V = switch word of the build
def extra(p):
    if '&' in p:                                                          # A&B = both at the same time
        Q = [PH[x]() if x in PH else extra(x) for x in p.split('&')]; return [y for q in Q for y in q[0]], ['wait %d' % MS], [y for q in reversed(Q) for y in q[2]]
    if p[:3] == 'sw-':                                                    # words from build/vpsw.json: new values during the phase, old ones afterwards
        J = [x for n in p[3:].split('+') for x in json.load(open('@BO3@/build/vpsw.json'))['sw'][n]]; return ['w32 %s %s' % (a, n) for a, n, o in J] + ['wait 500'], ['wait %d' % MS], ['w32 %s %s' % (a, o) for a, n, o in J]
    if p == 'fig': return ['w32 1cc57fc 32a20000', 'w32 1cc5874 32a50000', 'wait 500'], ['wait %d' % MS], ['w32 1cc57fc b81e80', 'w32 1cc5874 bc8280']   # figures with bones in the constants (figload.py on first)
    m = re.fullmatch(r'(look|silh|bt|tree|threat|touch|pathend)(\d+)', p)   # server work less often, number = mask (srvload.py on first)
    if m: a = 0x32a80000 + 4 * ['look', 'silh', 'bt', 'tree', 'threat', 'touch', 'pathend'].index(m[1]); return ['w32 %x %x' % (a, int(m[2])), 'wait 500'], ['wait %d' % MS], ['w32 %x 0' % a]
    if re.fullmatch(r'mf[0-9a-f]+', p): return ['w32 2c9e810 ' + p[2:], 'wait 500'], ['wait %d' % MS], ['w32 2c9e810 3f']      # main thread proposals, set bits = off (mainload.py on first)
    if p == 'figoff': return ['w32 1b7e508 379a80', 'w32 2552460 379a80', 'wait 500'], ['wait %d' % MS], ['w32 1b7e508 379b00', 'w32 2552460 379b00']      # patched EBOOT: figures with the texture again
    if re.fullmatch(r'pm[0-9a-f]+', p): return ['w32 2c90e90 ' + p[2:], 'wait 500'], ['wait %d' % MS], ['w32 2c90e90 0']      # patched EBOOT: main thread parts, set bits = off
    if p == 'look1off': return ['dvar 2c38a7c 1', 'wait 500'], ['wait %d' % MS], ['dvar 2c38a7c 0']      # look-at trace of the player off (measuring only)
    if p == 'txl':                                                        # texture reads of the two main vertex programs of the figures replaced by plain copies (timing test, the figures collapse)
        J = {a: v for a, v in json.load(open('@BO3@/build/vptxl.json')).items() if a.startswith('33138') or a.startswith('33139') or a.startswith('3313a')}
        return ['w32 %s %s' % (a, v[1]) for a, v in J.items()] + ['wait 500'], ['wait %d' % MS], ['w32 %s %s' % (a, v[0]) for a, v in J.items()]
    m = re.fullmatch(r'no([\d+]+)', p)
    if m: K = m[1].split('+'); return ['skip %s 1' % k for k in K] + ['wait 500'], ['wait %d' % MS], ['skip %s 0' % k for k in K]
    m = re.fullmatch(r'clip(\d+)(?:x(\d+)x(\d+))?', p)                     # clipNN = step NN draws only into 8x8 pixels: the work on the vertices is left; clipNNxWxH = other size
    if m: return ['clip %s %s %s' % (m[1], m[2] or 8, m[3] or 8), 'wait 500'], ['wait %d' % MS], ['clip 0 0 0']
    m = re.fullmatch(r'sw(\w+)=(-?\d+)', p); G = json.load(open('@BO3@/build/bo3zmg.json'))['switches']; a = int(G[m[1]], 16)
    return ['w32 %x %x' % (a, int(m[2]) & 0xffffffff), 'wait 500'], ['wait %d' % MS], ['w32 %x 0' % a]
def dur(L): return sum(int(x.split()[1]) for x in L if x.split()[0] in ('wait', 'pad')) / 1000
if __name__ == '__main__':
    seq = sys.argv[1].split(',') * int(sys.argv[2]); name = sys.argv[3]; L = []
    import os; frozen = os.environ.get('FROZEN')                          # FROZEN=1: the pause menu stands open during all phases, the scene does not move (FROZEN=yaw: view direction)
    if frozen: L += [HOME if frozen == '1' else 'tp 857 -5331 128 0 ' + frozen, 'wait 700', 'pad 150 0008', 'wait 2500']
    for p in seq: q = PH[p]() if p in PH else extra(p); q = q if isinstance(q, tuple) else ([], q, []); L += ([] if frozen else [HOME, 'wait 300']) + q[0] + ['mark ' + p] + q[1] + ['mark ende'] + q[2]
    if frozen: L += ['pad 150 0008', 'wait 600']
    L += ['where']; t = '\n'.join(L); assert len(t) < 4000, len(t)
    f = ftp(); time.sleep(1); old = get(f, T + 'tee_auto_ok.txt'); time.sleep(1); put(f, (t + '\nend\n').encode(), T + 'tee_auto.txt'); f.quit(); t0 = time.time()
    time.sleep(3); k = re.search(r'GPU: (\d+) Mhz \| VRAM: (\d+)/(\d+)', web('/gpuclock.ps3')[1]); k = 'Takt im Spiel ' + ('/'.join(k.groups()) if k else 'unbekannt')
    time.sleep(max(0, dur(L) + 1.5 - (time.time() - t0))); f = ftp()
    for _ in range(4):
        a = get(f, T + 'tee_auto_ok.txt')
        if a and a != old and b'done ' in a: break
        time.sleep(3)
    else: print('KEINE ANTWORT'); sys.exit(1)
    time.sleep(6); d = get(f, T + 'tee_bo3_auto.txt'); f.quit()
    for n, b in (('.txt', d), ('_marks.txt', a)): open('@BO3@/logs/zm6/' + name + n, 'wb').write(b)
    print(a.decode('latin1')[-160:]); open('@BO3@/logs/zm6/' + name + '_takt.txt', 'w').write(k); print('gespeichert', name, len(d), k)
