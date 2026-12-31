"""offl2.py: runs 'fpx.py offline' for the measuring versions var/*.py with its files in my own folder"""
import sys; sys.argv=['x']; sys.path[:0]=['@BO3@/build/wf2/fx','@BO3@/build/wf1/prefetch/ppc','@BO3@/build/wf2/fpload','@BO3@/src']
import fpx, pickle; fpx.X='@BO3@/build/wf2/fx/x/'
fpx.offline(['@BO3@/build/wf2/fx/var/%s.py@effect_simple'%v for v in ('v5','v7','flat','tex','tex2','dep','texdep')])
