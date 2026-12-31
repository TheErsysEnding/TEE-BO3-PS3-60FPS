"""oldneg.py: the random test with the generator before the repair: does the test see the mistake?"""
import sys; sys.argv=['x']; sys.path.insert(0,'@BO3@/build/wf2/fx')
import importlib.util as iu, eqtest, numpy as np
sp=iu.spec_from_file_location('fxgen_old','@BO3@/build/wf2/fx/x/fxgen_v6neg.py'); g=iu.module_from_spec(sp); sp.loader.exec_module(g)
T=eqtest.templates(); new=eqtest.fxgen.text
for nm,f in (('BEFORE THE REPAIR',g.text),('REPAIRED',new)):
    eqtest.fxgen.text=f; print(nm,flush=True)
    for n in (('ee56714d',) if f is g.text else list(eqtest.fxgen.ROLE)): eqtest.test(n,T,np.random.default_rng(5))
