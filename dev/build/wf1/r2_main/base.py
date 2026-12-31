"""base.py: machine with the newest build (zm_t35s) and a snapshot, whole picture of the main thread or one server frame.
from base import *; m = mk('fire', 'main'); r = go(m)
The old parts are assembled only once (bld/cache.pkl), in the own folder: other agents build the same files in build/live at the same time."""
import sys, os, io, contextlib, hashlib, pickle, json
ELF = os.environ.get('ELF', '@BO3@/build/patch/%s.elf' % os.environ.get('TB', 'zm_t35s')); BLD = '@BO3@/build/wf1/r2_main/bld/'
SYM = {}                                                  # symbols of the parts built last
def cached(PL):
    """partlive.build with a memory"""
    if hasattr(PL, '_plain'): return PL
    PL._plain = PL.build; F = BLD + 'cache.pkl'; C = pickle.load(open(F, 'rb')) if os.path.exists(F) else {}
    def build(name, files, defs, at):
        h = hashlib.sha1(repr((name, at, sorted(defs.items()), [open(p if ':' in p else '@BO3@/' + p, 'rb').read() for p in files])).encode()).hexdigest()
        if h not in C: o, PL.O = PL.O, BLD; C[h] = PL._plain(name, files, defs, at); PL.O = o; pickle.dump(C, open(F, 'wb'))
        SYM[name] = C[h][1]; return C[h]
    PL.build = build; return PL
def load(snap, elf=ELF):
    g = {}; sa = sys.argv; b0 = os.environ.get('BUILD'); sys.argv = ['x', '@BO3@/build/live/ready1.json']; os.environ['BUILD'] = 'bo3zm19s'; sys.path[:0] = [p for p in ('@BO3@/src', '@BO3@/build/wf1/replay') if p not in sys.path]
    sys.modules.pop('partlive', None); import partlive as PL; cached(PL)
    sys.argv = ['x', elf, snap, 'main', 'old=@BO3@/build/patch/zm_all10.elf']
    src = open('@BO3@/build/wf1/lead/allelf.py', encoding='utf8').read().replace("exec('def machine1' + tail)", "exec(('def machine1' + tail).split('bad = 0')[0])")
    exec(compile(src, "allelf", "exec"), g); sys.modules.pop('partlive', None)
    if b0 is None: os.environ.pop('BUILD')
    else: os.environ['BUILD'] = b0
    sys.argv = sa; return g
_G = {}
def mk(snap='fire', who='main', k='1', elf=ELF):
    if (snap, elf) not in _G: _G[(snap, elf)] = load(snap, elf)
    g = _G[(snap, elf)]; g['real'].SNAP = '@BO3@/logs/snap/' + snap; return g['machine1'](who, k)
def go(m, who='main', snap='fire', elf=ELF, limit=10 ** 8): return _G[(snap, elf)]['run'](m, who, limit)
