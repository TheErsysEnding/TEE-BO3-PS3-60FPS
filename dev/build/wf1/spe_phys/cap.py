"""cap.py snap: plays one picture of the main thread and writes the input of the physics workers to cap/<snap>_<n>_coll|phys.bin"""
import sys, os; os.environ['OPENBLAS_NUM_THREADS'] = '1'; sys.path.insert(0, '@BO3@/build/wf1/r2_waitscene'); from pic import *
H2 = '@BO3@/build/wf1/spe_phys/'; os.makedirs(H2 + 'cap', exist_ok=True)
import subprocess
def build():
    so = H2 + 'cap.so'
    if not os.path.exists(so) or any(os.path.getmtime(H2 + f) > os.path.getmtime(so) for f in ('cap.c', 'spucore.c', 'spuops.h')):
        r = subprocess.run(['wsl', '-e', 'sh', '-c', 'cd @BO3_WSL@/build/wf1/spe_phys && gcc -O2 -march=x86-64-v3 -fno-strict-aliasing -w -shared -fPIC -I@BO3_WSL@/src/ppc -o cap.so cap.c -lm'], capture_output=True, text=True, stdin=subprocess.DEVNULL, env=dict(os.environ, MSYS_NO_PATHCONV='1')); print(r.stdout, r.stderr); assert r.returncode == 0
    return so
def capture(s, name, **k):
    build(); m = pic(s, nuge=0, **k); m.post('L', ppcrun.lin(H2 + 'cap.so').encode() + b'\0'); m.hook(0x59347c, c='cap_job', log=False); m.map(0x41800000, 0x1000); m.write(0x41800000, ('@BO3_WSL@/build/wf1/spe_phys/cap/' + name).encode() + bytes(16)); m.hook(0x5934ec, ret=0) if 0 else None
    a = 0xdcff20; m.hook(a, c='cap_name', log=False); m.call(a, 0x41800000, check=False); m.keep(); return m
if __name__ == '__main__':
    for s in sys.argv[1:]:
        m = capture(s, s); r = go(m); print(s, r.n, m.where(r)[:200]); m.close()
