"""mkjob.py name file.bin@address ..: like spu/spusim.py + spu/mk.sh, but every 8 KB of code is one object file, kept in /tmp/models_c under the name of its contents: after a change only the changed parts are compiled again"""
import sys, os, re, subprocess, hashlib
def make(name, files):
    H = '@BO3@/build/wf2/models/v2/spu/'; env = dict(os.environ, PYTHONIOENCODING='utf8', MSYS_NO_PATHCONV='1'); c = H + 'x_%s.c' % name
    r = subprocess.run([sys.executable, H + 'spusim.py', c] + files, capture_output=True, text=True, env=env); assert r.returncode == 0, r.stderr[-2000:]
    t = open(c, encoding='utf8').read(); os.remove(c); P = re.split(r'(?m)^(?=static int run_)|^(?=static int \(\*const F)', t); K = []; os.makedirs(H + 'c', exist_ok=True)
    for p in P[1:-1]:
        k = re.match(r'static int run_([0-9a-f]+)', p)[1]; src = '#include "../spusim.h"\n' + p.replace('static int run_%s(' % k, 'int NAME(', 1); h = hashlib.md5(src.encode()).hexdigest()[:12]; K.append((k, h)); f = H + 'c/%s.c' % h
        if not os.path.exists(f): open(f, 'w', newline='\n').write(src)
    main = '#include "spusim.h"\n' + ''.join('int r_%s(u32 *);\n' % h for h in sorted({h for k, h in K})) + 'static int (*const F[32])(u32 *) = { %s };\n' % ', '.join('[0x%s] = r_%s' % (k, h) for k, h in K) + P[-1].split('\n', 1)[1]
    open(H + 'm_%s.c' % name, 'w', newline='\n').write(main); hs = sorted({h for k, h in K})
    sh = 'mkdir -p /tmp/models_c; cd @BO3_WSL@/build/wf2/models/v2/spu || exit 1; for h in %s; do [ -f /tmp/models_c/$h.o ] || gcc -O1 -w -I. -DNAME=r_$h -c -o /tmp/models_c/$h.o c/$h.c || exit 1; done; gcc -O1 -w -I. -o /tmp/models2_%s jobsim.c m_%s.c %s -lm && ls -l /tmp/models2_%s' % (' '.join(hs), name, name, ' '.join('/tmp/models_c/%s.o' % h for h in hs), name)
    open(H + 'mk_%s.sh' % name, 'w', newline='\n').write(sh + '\n'); r = subprocess.run(['wsl', '-e', 'sh', '@BO3_WSL@/build/wf2/models/v2/spu/mk_%s.sh' % name], capture_output=True, text=True, stdin=subprocess.DEVNULL, env=env); print(name, r.stdout.strip()[-200:], r.stderr[-1500:]); os.remove(H + 'mk_%s.sh' % name)
    return r.returncode
if __name__ == '__main__': sys.exit(make(sys.argv[1], sys.argv[2:]))
