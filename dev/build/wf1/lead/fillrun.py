"""fillrun.py snap: whole picture of the main thread with the part fill off and on; memory at the end must be the same"""
import sys, json; sys.path.insert(0, '@BO3@/build/wf1/replay'); from run_sv import *
import real; real.SNAP = '@BO3@/logs/snap/' + sys.argv[1]
P = json.load(open('@BO3@/build/live/fill.json')); BIN = open('@BO3@/build/live/fill.bin', 'rb').read(); SYM = {'fi_anim': 0xd40934, 'fi_phys': 0xd40880, 'fi_wait': 0xd408d4}
import subprocess, re
nm = subprocess.run(['@SDK@/cell/host-win32/ppu/bin/ppu-lv2-nm.exe', '@BO3@/build/live/fill.elf'], capture_output=True, text=True).stdout; S = {l.split()[2]: int(l.split()[0], 16) for l in nm.splitlines() if len(l.split()) == 3}
print({k: '%x' % S[k] for k in ('fi_anim', 'fi_phys', 'fi_wait', '.anim_all') if k in S})
def new(on, ms=25):
    m = mainthread(ms=ms); seen = []; quiet(m, seen); m.write(0x1238f8c, b'\0'); m.skipjobs(); m.hook(0x5d7610, ret=1); m.option('tbstep', 0)
    m.write(0xd40000, BIN); m.write(0x2c98800, b'\0' * 0x80); m.w32(0x2c98800, 1); m.w32(0x2c98840, on)
    for a, t in ((0x16b87c, 'fi_anim'), (0x6753ac, 'fi_phys'), (0x5934ec, 'fi_wait')): m.w32(a, 0x48000000 | ((S[t] - a) & 0x3fffffc))
    m.log = []
    for a, n in ((S['.anim_all'], 'anim_all'), (S['fi_wait'], 'wait'), (S['fi_phys'], 'phys'), (0x61e640, 'jobwait')):
        def h(mm, n=n):
            if n != 'jobwait' or (mm.regs.lr & 0xffffffff) in range(0x5934ec, 0x593600): m.log.append((n, '%x' % (mm.regs.lr & 0xffffffff), '%x' % (mm.regs.r[3] & 0xffffffff)))
            return 0 if n == 'jobwait' else 'original'
        m.hook(a, py=h)
    return m
def mem(A): return {a + i: b[i] for a, o, b in A for i in range(len(b))}
R = {}
for on in (0, 1):
    m = new(on); r = m.call(0x1e4de4, limit=2 * 10 ** 8, check=False); R[on] = (m, r, mem(m.changed())); print(on, 'instructions', r.n, m.where(r)[:70], m.log[:12], len(m.log))
A, B = R[0][2], R[1][2]; a, b = R[0][0], R[1][0]
d = sorted(x for x in set(A) | set(B) if not 0x2c98800 <= x < 0x2c98880 and (A[x] if x in A else a.read(x, 1)[0]) != (B[x] if x in B else b.read(x, 1)[0])); g = []
for x in d:
    if g and x - g[-1][1] <= 8: g[-1][1] = x
    else: g.append([x, x])
print('changed bytes', len(A), len(B), 'different', len(d), ['%x+%x' % (u, v - u + 1) for u, v in g][:12]); print('FILLW', b.read(0x2c98840, 24).hex())
