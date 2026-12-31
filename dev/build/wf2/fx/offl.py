"""offl.py: runs 'fpx.py offline' for my templates with its files in my own folder (the lead may be using fpx.py at the same time)"""
import sys; sys.argv=['x']; sys.path[:0]=['@BO3@/build/wf2/fx','@BO3@/build/wf1/prefetch/ppc','@BO3@/build/wf2/fpload','@BO3@/src']
import fpx, pickle; fpx.X='@BO3@/build/wf2/fx/x/'
fpx.offline(['@BO3@/build/wf2/fx/fxbet.py@effect_simple'])
