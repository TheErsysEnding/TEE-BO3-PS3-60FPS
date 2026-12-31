"""mk.py name folder [base=job.bin] [def=-DSTART=..] [noimg]: builds one version of the part "cut" out of <folder> (cut.c cut.h start.S stub.S cut.ld) into bench/b/<name>/ and the tester /tmp/attack_shadow/<name> (WSL).
Own copy of the author's mkimg.py + mkrun2.py with own folders; the job is the original one of the game or 'base'"""
import sys, os, re, struct, subprocess, hashlib, shutil
B = '@BO3@/build/wf2/attack_shadow/bench/'; name, src = sys.argv[1], sys.argv[2].replace('\\', '/').rstrip('/') + '/'; O = dict(x.split('=', 1) for x in sys.argv[3:] if '=' in x); base = O.get('base', '@BO3@/build/spe/r_draw_depth.bin'); DEF = O.get('def', '')
D = B + 'b/%s/' % name; os.makedirs(D, exist_ok=True); W = lambda p: p.replace('C:', '/mnt/c')
def wsl(c, chk=True):
    r = subprocess.run(['wsl', '-e', 'sh', '-c', c], stdin=subprocess.DEVNULL, capture_output=True, text=True, env=dict(os.environ, MSYS_NO_PATHCONV='1'))
    if chk and r.returncode: print(r.stdout[-3000:], r.stderr[-3000:]); sys.exit(1)
    return r.stdout + r.stderr
for f in ('cut.c', 'cut.h', 'start.S', 'stub.S', 'cut.ld'): shutil.copyfile(src + f, D + f)
P = '/usr/local/ps3dev/spu/bin/spu-'
old = open(D + 'cut.bin', 'rb').read() if os.path.exists(D + 'cut.bin') else b''
o = wsl('cd %s && %sgcc -O2 -fno-strict-aliasing -fno-exceptions -fno-asynchronous-unwind-tables -ffreestanding -nostdlib -Wall -Wno-misleading-indentation -mdual-nops=0 %s -T cut.ld -o cut.elf start.S cut.c -lgcc && %sobjcopy -O binary -j .text cut.elf cut.bin && %snm -n cut.elf | grep -i " [tTbBdD] " | tail -3' % (W(D), P, DEF, P, P)); print(o.strip()[-600:])
size = (os.path.getsize(D + 'cut.bin') + 127) & ~127; print('program', os.path.getsize(D + 'cut.bin'), 'bytes, loaded', size)
d = bytearray(open(base, 'rb').read()); blob = 0xd42000
wsl('cd %s && %sgcc -nostdlib -DSIZE=%d -Wl,-Ttext=0x19d10,--defsym,g2ce8=0x6ce8,--defsym,g2f78=0x6f78,--defsym,g4428=0x8428,--defsym,lstat=0x27004,--defsym,lrigid=0x27008 -o stub.elf stub.S && %sobjcopy -O binary -j .text stub.elf stub.bin && %snm stub.elf > stub.txt' % (W(D), P, size, P, P))
S = {l.split()[2]: int(l.split()[0], 16) for l in open(D + 'stub.txt') if len(l.split()) == 3}; s = bytearray(open(D + 'stub.bin', 'rb').read()); assert len(s) <= 112, len(s)
struct.pack_into('>I', s, 0, 0x48000000 | blob - 0x2070 - 0xbddf90); g = lambda a: struct.unpack_from('>I', d, a)[0]; p = lambda a, v: struct.pack_into('>I', d, a, v); brsl = lambda a, t: 0x33000000 | ((t - (a + 0x4000)) >> 2 & 0xffff) << 7
if 'noimg' not in sys.argv:
    assert not any(d[0x15d10:0x15d80]); d[0x15d10:0x15d10 + len(s)] = s
    assert g(0x2f74) == 0x33000000 | ((0x2ce8 - 0x2f74) >> 2 & 0xffff) << 7 and g(0x3ab8) == 0x42000003 | 0x7af8 << 7 and g(0x51d8) == 0x33000000 | ((0x4428 - 0x51d8) >> 2 & 0xffff) << 7 and g(0xfb58) == 0x42000003 | 0x13b98 << 7
    p(0x2f74, brsl(0x2f74, S['s1'])); p(0x3ab8, 0x42000003 | S['s2'] << 7); p(0x51d8, brsl(0x51d8, S['s3'])); p(0xfb58, 0x42000003 | (S['s2'] + 1) << 7)
open(D + 'job.img', 'wb').write(d)
# translate: the game's job only once per image, our code every time
def translate(files, pages, tag):
    key = hashlib.md5(b''.join(open(f.split('@')[0], 'rb').read() + f.split('@')[1].encode() for f in files) + open(B + 'spusim2.py', 'rb').read()).hexdigest()[:12]; mark = B + 'c/%s.%s' % (tag, key)
    if os.path.exists(mark): return open(mark).read().split()
    c = D + 'all.c'; r = subprocess.run([sys.executable, B + 'spusim2.py', c] + files, capture_output=True, text=True, env=dict(os.environ, PYTHONIOENCODING='utf8')); print(tag, r.stdout.strip()[-300:], r.stderr[-500:])
    Q = {}; N = []
    for l in open(c, encoding='utf8'):
        if l.startswith('case '): Q.setdefault(int(l.split(':')[0][5:], 16) >> 12, []).append(l.rstrip('\n'))
    os.remove(c)
    for k, v in sorted(Q.items()):
        t = '#include "../spusim.h"\n#undef BR\n#undef STOP\n#undef BAD\n#define STOP(a) do { stopat = a; *ret = 1; return 0; } while (0)\n#define BAD(a, m) do { printf("unknown %%s at %%#x\\n", m, a); *ret = -1; return 0; } while (0)\n#define BR(t) do { pc = (t); if (pc >> 12 == 0x%x) goto top; return pc; } while (0)\nu32 run_%02x(u32 pc, int *ret) { Q T; const Q Z={{0}}; u32 x; int i; (void)x; (void)i; (void)Z; top: switch(pc) {\n%s\n} return 0x%x; }\n' % (k, k, '\n'.join(v), (k + 1) << 12)
        n = '%02x_%s' % (k, hashlib.md5(t.encode() + open(B + 'spusim.h', 'rb').read()).hexdigest()[:10]); N.append(n)
        if not os.path.exists(B + 'c/%s.c' % n): open(B + 'c/%s.c' % n, 'w', newline='\n').write(t)
    open(mark, 'w').write(' '.join(N)); return N
N = translate([D + 'job.img@4000'], None, 'job') + translate([D + 'cut.bin@27000'], None, 'cut'); K = sorted(int(n[:2], 16) for n in N)
open(D + 'main.c', 'w', newline='\n').write('#include "../../spusim.h"\n' + ''.join('u32 run_%02x(u32,int*);\n' % k for k in K) + 'void poison(u32, u32); u32 way(u32); int run(u32 pc) { int ret = 0; u32 last = 0; for (;;) { if (pc == 0x27004 || pc == 0x27008) pc = way(pc); if (last >= 0x27000 && pc < 0x27000 && pc >= 0x4000) poison(last, pc); last = pc; if (pc == 0x17d00) { stopat = 0x3fffc; return 1; } if (pc == 0x3fffc) { stopat = pc; return 1; } switch (pc >> 12) {\n' + ''.join('case 0x%x: pc = run_%02x(pc, &ret); break;\n' % (k, k) for k in K) + 'default: printf("no code at %#x\\n", pc); return -1; } if (ret) return ret; } }\n')
sh = 'T=/tmp/attack_shadow; mkdir -p $T; cd %s && for f in %s; do [ -f $T/$f.o ] || gcc -O1 -w -fno-pic -fno-stack-protector -c -o $T/$f.o c/$f.c || exit 1; done; gcc -O2 -w -fno-pic -no-pie %s -Ib/%s -I. -DIMG=\\"%sjob.img\\" -o $T/%s asim.c %s b/%s/main.c -lm -lpthread && ls -la $T/%s' % (W(B), ' '.join(N), DEF, name, W(D), name, ' '.join('$T/%s.o' % n for n in N), name, name)
open(D + 'build.sh', 'w', newline='\n').write(sh + '\n'); print(wsl('sh %sbuild.sh' % W(D)).strip()[-1500:])
