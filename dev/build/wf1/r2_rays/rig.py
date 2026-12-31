"""rig.py: machines with the newest program (zm_t35s.elf) on the memory of a snapshot; rig(snap, who) -> machine ready to run one whole picture (main) or one server frame (server); run(m, who)"""
import sys, os
os.environ.setdefault('OPENBLAS_NUM_THREADS', '1'); os.environ['PPCDEV'] = '@BO3@/src/ppc'; os.environ.setdefault('BUILD', 'bo3zm19s')
NEWELF = os.environ.get('NEWELF', '@BO3@/build/patch/zm_t35s.elf')
_src = open('@BO3@/build/wf1/lead/allelf.py', encoding='utf8').read()
_src = _src.replace("exec('def machine1' + tail)", "exec(('def machine1' + tail).split('bad = 0')[0])")
_g = {}
def load(snap='fire', who='main', old=None):
    """-> dictionary with machine1, run, mem, real, PL"""
    global _g
    sys.argv = ['x', NEWELF, snap, who] + (['old=' + old] if old else [])
    _g = {'__name__': 'rigged'}
    exec(compile(_src, 'allelf', 'exec'), _g)
    return _g
def rig(snap='fire', who='main', k='1'):
    g = load(snap, who); m = g['machine1'](who, k); m.g = g; return m
def run(m, who='main', limit=10 ** 8): return m.g['run'](m, who, limit)
