"""mkline36.py: lines for processor parts on the build bo3zmt36s (every accepted processor part is built in): chip out of the way (clip 1 8 8), a load on the main thread, everything back at the end"""
import subprocess, sys, os, re
B = '@BO3@/build/'; T = B + 'live/t36/'
def places(cfg):
    r = subprocess.run([sys.executable, '@BO3@/src/partlive.py', cfg], capture_output=True, text=True, env=dict(os.environ, BUILD='bo3zmt36s', PYTHONIOENCODING='utf8', OPENBLAS_NUM_THREADS='1'), cwd='@BO3@/src').stdout
    return {k: int(v, 16) for k, v in re.findall(r"'(\w+)': '([0-9a-f]+)'", r)}
bl = lambda a, t, l=0: '%08x' % (0x48000000 | l | (t - a) & 0x3fffffc)
s = lambda x: x.replace(',', '; ')
def up(u): return 'python remote.py "%s" 12' % u[1:] if u[0] == '!' else 'python partlive.py ../build/%s upload' % u
def line(uploads, on, stat, off, load=0x26f70, show=''):
    late = places(B + 'live/r2b/last.json')['d_late']
    return ' && '.join(up(u) for u in ['live/r2b/last.json'] + uploads) + ' && python remote.py "clip 1 8 8; w32 2c9ed04 %x; code 1e4ce4 %s; %s; wait 1500; where" 15' % (load, bl(0x1e4ce4, late, 1), s(on) or 'where') \
        + ' && ' + ' && sleep 3 && '.join('python statab.py ' + x for x in ([stat] if isinstance(stat, str) else stat)) + '; r=$?; sleep 2; python remote.py "%s%s; wait 500; w32 2c9ed04 0; code 1e4ce4 48000631; clip 0 0 0; wait 800; where" 20; exit $r' % (show, s(off) or 'where')
